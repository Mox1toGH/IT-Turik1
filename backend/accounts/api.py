import secrets
import logging
from urllib.parse import urlencode

import httpx
import phonenumbers
from asgiref.sync import sync_to_async
from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from ninja import File, Query, Router
from ninja.pagination import paginate
from backend.pagination import APIPageNumberPagination
from ninja.errors import HttpError
from ninja.files import UploadedFile
from backend.auth import JWTAuth
from backend.auth_throttling import (
    ChangePasswordIPThrottle,
    ChangePasswordUserThrottle,
    LoginIPThrottle,
    LoginIdentityThrottle,
    PasswordResetConfirmIPThrottle,
    PasswordResetIPThrottle,
    PasswordResetIdentityThrottle,
    RegisterIPThrottle,
    UsernameAvailabilityIPThrottle,
)
from backend.media import absolute_media_url
from backend.uploads import validate_and_clean_image
from backend.auth_cookies import auth_response, clear_auth_cookies, csrf_response, require_csrf
from backend.permissions import Permission, is_platform_admin, require_permission
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

from evaluation.models import JuryAssignment, LeaderboardEntry
from teams.models import Team, TeamMember
from tournaments.models import Tournament, TournamentTeamRegistration

from .models import RoleActivationCode, User
from .google_calendar import (
    GOOGLE_AUTH_URI,
    GOOGLE_TOKEN_URI,
    SCOPES,
    generate_code_challenge,
    generate_code_verifier,
)
from .tasks import send_html_email_task, sync_google_calendar_task

from backend.schemas import ErrorResponse
from backend.errors import raise_api_error
from http import HTTPStatus
from .schemas import (
    ActivationResponse,
    AdminUserResponse,
    AdminUserUpdateRequest,
    ChangePasswordRequest,
    GoogleAuthRequest,
    GoogleAuthResponse,
    GoogleCalendarCallbackRequest,
    GoogleCalendarConnectResponse,
    GoogleCalendarStatusResponse,
    GetUserProfileResponse,
    GetUserResponse,
    LoginRequest,
    LoginResponse,
    PasswordResetConfirmRequest,
    PasswordChangedResponse,
    PasswordResetCompletedResponse,
    PasswordResetLinkValidationResponse,
    PasswordResetRequestedResponse,
    PasswordResetRequest,
    PublicUserResponse,
    RegisterRequest,
    RegisterResponse,
    RoleActivationCodeGenerateRequest,
    RoleActivationCodeGenerateResponse,
    RoleActivationCodeListFilters,
    RoleActivationCodeListResponse,
    RoleActivationCodeResponse,
    TeamUserListResponse,
    TokenRefreshResponse,
    UsernameAvailabilityResponse,
    UserAvatarResponse,
    UserListFilters,
    UpdateUserProfileResponse,
    UserTournamentHistoryItemResponse,
    UserUpdateRequest,
)

router = Router(tags=['accounts'])

GENDER_OPTIONS = {'female', 'male'}
BENEFIT_OPTIONS = {
    'none',
    'large_family',
    'low_income_family',
    'single_parent',
    'child_with_disability',
    'fallen_service_member_family',
    'military_combatant_family',
    'foster_family',
    'other',
}
SCHOOL_GRADES = {'5', '6', '7', '8', '9', '10', '11'}
REGION_OPTIONS = {
    'АР Крим', 'Київська', 'Тернопільська', 'Вінницька', 'Кіровоградська', 'Харківська',
    'Волинська', 'Луганська', 'Херсонська', 'Дніпропетровська', 'Львівська', 'Хмельницька',
    'Донецька', 'Миколаївська', 'Черкаська', 'Житомирська', 'Одеська', 'Чернівецька',
    'Закарпатська', 'Полтавська', 'Чернігівська', 'Запорізька', 'Рівненська',
    'Івано-Франківська', 'Сумська',
    'Тимчасово перебуваю не за основним місцем проживання (ВПО)',
    'Проживаю за кордоном',
}
DISCOVERY_SOURCE_OPTIONS = {
    'Від друзів або однокласників',
    'Від батьків',
    'Із соціальних мереж Star for Life Ukraine',
    'Від громадської або благодійної організації',
    'З інших соціальних мереж або інформаційних ресурсів',
    'Раніше брав(-ла) участь у програмах Star for Life Ukraine',
    'Від учителя/представника школи',
}


@router.get('/csrf', auth=None, operation_id='getCsrfToken')
def get_csrf_token(request):
    return csrf_response(request)


@router.post('/logout', auth=None, operation_id='logout')
def logout(request):
    require_csrf(request)
    refresh_token = request.COOKIES.get(settings.JWT_REFRESH_COOKIE_NAME)
    if refresh_token:
        try:
            RefreshToken(refresh_token).blacklist()
        except TokenError:
            # The browser should still be logged out if its refresh token is
            # already expired or malformed.
            pass
    return clear_auth_cookies(JsonResponse({'detail': 'Logged out.'}))

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

logger = logging.getLogger(__name__)


def _blacklist_user_refresh_tokens(user):
    for outstanding in OutstandingToken.objects.filter(user=user).iterator():
        BlacklistedToken.objects.get_or_create(token=outstanding)


def _user_response_data(user, request, teams=None):
    # `teams` lets a caller that already has the list (or wants to control how
    # it is fetched) pass it in. Otherwise use the public relation, which reuses
    # a prefetch_related('teams') if the caller did one, and issues a single
    # query if not.
    if teams is None:
        teams = list(user.teams.all())
    avatar = absolute_media_url(user.avatar, {'request': request}) if user.avatar else None
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'role': user.role,
        'full_name': user.full_name or '',
        'phone': user.phone or '',
        'city': user.city or '',
        'is_staff': user.is_staff,
        'created_at': user.date_joined,
        'needs_onboarding': user.needs_onboarding,
        'teams': [
            {
                'id': team.id,
                'name': team.name,
                'contact_telegram': team.contact_telegram or '',
                'contact_discord': team.contact_discord or '',
            }
            for team in teams
        ],
        'active_tournament': None,
        'avatar': avatar or '',
    }


def _team_user_list_data(user, request):
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'full_name': user.full_name,
        'city': user.city,
        'avatar': absolute_media_url(user.avatar, {'request': request}) if user.avatar else '',
    }


def _public_user_data(user, request):
    return {
        'id': user.id,
        'username': user.username,
        'full_name': user.full_name or '',
        'avatar': absolute_media_url(user.avatar, {'request': request}) if user.avatar else '',
    }

def _get_user_by_uid(uidb64: str):
    try:
        return User.objects.get(pk=urlsafe_base64_decode(uidb64).decode())
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None


def _check_password_or_400(password: str, user=None) -> None:
    try:
        validate_password(password, user=user)
    except DjangoValidationError as exc:
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            "Password validation failed.",
            {
                "password": exc.messages[0]
            },
        )

def send_html_email(
    subject: str,
    template_name: str,
    context: dict,
    recipient: str,
) -> None:
    """Queue a HTML email for background delivery via Celery."""
    send_html_email_task.delay(subject, template_name, context, recipient)

def _send_link_email(
    user,
    path: str,
    template_name: str,
    subject: str,
    intro: str,
) -> None:
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    base = getattr(settings, "FRONTEND_URL", "").rstrip("/")
    link = f"{base}/{path}/{uid}/{token}/"

    send_html_email(
        subject=subject,
        template_name=template_name,
        context={
            "username": user.username,
            "title": subject,
            "secondary_message": intro,
            "action_url": link,
        },
        recipient=user.email,
    )


def _active_counts() -> dict:
    """Available activation-code counts per role, in a single GROUP BY query.

    The previous comprehension issued one COUNT(*) per role; this computes all
    three at once and fills in zeroes for roles with no rows.
    """
    counts = {
        row['role']: row['total']
        for row in RoleActivationCode.objects.filter(is_used=False, is_revoked=False)
        .values('role')
        .annotate(total=Count('id'))
    }
    return {role: counts.get(role, 0) for role in ('jury', 'organizer', 'admin')}


# --------------------------------------------------------------------------
# Registration / activation / auth
# --------------------------------------------------------------------------

@router.get(
    '/username-availability',
    auth=None,
    throttle=[UsernameAvailabilityIPThrottle(settings.AUTH_USERNAME_CHECK_IP_RATE)],
    operation_id='checkUsernameAvailability',
    url_name='username_availability',
    response={200: UsernameAvailabilityResponse, 400: ErrorResponse},
)
def check_username_availability(request, username: str):
    if not username or len(username) > 150:
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            'Validation failed.',
            {'username': 'Username must be between 1 and 150 characters.'},
        )

    return {
        'available': not User.objects.filter(username__iexact=username).exists(),
    }


@router.post(
    '/register',
    auth=None,
    throttle=[RegisterIPThrottle(settings.AUTH_REGISTER_IP_RATE)],
    operation_id='registerUser',
    url_name="register",
    response={201: RegisterResponse, 400: ErrorResponse},
)

# TODO: split every api validator into separate file
def register_user(request, payload: RegisterRequest):
    email = payload.email.strip()
    region = payload.region.strip()
    school_name = payload.school_name.strip()
    contact_discord = payload.contact_discord.strip()
    contact_telegram = payload.contact_telegram.strip()
    validation_errors = {}

    if not payload.username or len(payload.username) > 150:
        validation_errors['username'] = 'Username must be between 1 and 150 characters.'
    if region not in REGION_OPTIONS:
        validation_errors['region'] = 'Select one valid region or residence option.'
    if not school_name or len(school_name) > 255:
        validation_errors['school_name'] = 'Enter a full school name of at most 255 characters.'

    try:
        validate_email(email)
    except DjangoValidationError:
        validation_errors['email'] = 'Enter a valid email address.'

    if len(contact_discord) > 100:
        validation_errors['contact_discord'] = 'Discord contact must be at most 100 characters.'
    if len(contact_telegram) > 100:
        validation_errors['contact_telegram'] = 'Telegram contact must be at most 100 characters.'
    if not contact_discord and not contact_telegram:
        validation_errors['contact_telegram'] = 'Provide at least one Discord or Telegram contact.'
    if payload.gender not in GENDER_OPTIONS:
        validation_errors['gender'] = 'Select female or male.'
    if payload.school_grade not in SCHOOL_GRADES:
        validation_errors['school_grade'] = 'Select a valid school grade.'
    benefits = payload.benefits
    if not benefits or any(benefit not in BENEFIT_OPTIONS for benefit in benefits):
        validation_errors['benefits'] = 'Select at least one valid benefits option.'
    elif 'none' in benefits and len(benefits) > 1:
        validation_errors['benefits'] = 'No benefits cannot be combined with other options.'
    elif 'other' in benefits and not payload.benefits_other.strip():
        validation_errors['benefits_other'] = 'Describe the other benefit.'
    if len(payload.benefits_other) > 500:
        validation_errors['benefits_other'] = 'Other benefits must be at most 500 characters.'
    if not payload.discovery_source:
        validation_errors['discovery_source'] = 'Select at least one way you heard about us.'
    elif any(source not in DISCOVERY_SOURCE_OPTIONS for source in payload.discovery_source):
        validation_errors['discovery_source'] = 'Select valid ways you heard about us.'

    if validation_errors:
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Validation failed.', validation_errors)

    if User.objects.filter(username__iexact=payload.username).exists():
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            "Validation failed.",
            {
               "username": "A user with that username already exists."
            },
        )

    if User.objects.filter(email__iexact=email).exists():
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            "Validation failed.",
            {
                "email": "A user with that email already exists."
            },
        )

    user = User(
        username=payload.username,
        email=email,
        role=payload.role,
        full_name=payload.full_name,
        phone=payload.phone,
        city=region,
        school_name=school_name,
        gender=payload.gender,
        school_grade=payload.school_grade,
        benefits=payload.benefits,
        benefits_other=payload.benefits_other.strip(),
        contact_discord=contact_discord,
        contact_telegram=contact_telegram,
        discovery_source=payload.discovery_source,
        is_active=False,
    )
    _check_password_or_400(payload.password, user)

    with transaction.atomic():
        code = None
        if payload.role != 'team':
            code = (
                RoleActivationCode.objects.select_for_update()
                .filter(code=payload.activation_code, role=payload.role, is_used=False, is_revoked=False)
                .first()
            )
            if code is None:
                raise_api_error(
                    HTTPStatus.BAD_REQUEST,
                    "Validation failed.",
                    {
                        "activation_code": "Invalid or already used activation code."
                    }
                )

        user.set_password(payload.password)
        
        if user.role == 'admin':
            user.is_staff = True
            user.is_superuser = True

        user.save()

        if code is not None:
            code.is_used = True
            code.used_by = user
            code.save(update_fields=['is_used', 'used_by'])
        
    _send_link_email(
        user,
        "activate",
        "accounts/account_activation_email.html",
        "Activate your account",
        "Follow the link to activate your account:",
    )

    logger.info(
        'User registered',
        extra={'user_id': request.user.id, 'role': user.role}
    )

    return 201, {
        'username': user.username,
        'email': user.email,
        'role': user.role,
        'full_name': user.full_name,
        'phone': user.phone,
        'city': user.city,
    }


@router.patch(
    '/activate/{uidb64}/{token}',
    auth=None,
    operation_id='activateAccount',
    url_name="activate",
    response={200: ActivationResponse, 400: ErrorResponse},
)
def activate_account(request, uidb64: str, token: str):
    user = _get_user_by_uid(uidb64)
    if user is None or not default_token_generator.check_token(user, token):
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            "Activation link is invalid or expired."
        )

    user.is_active = True
    user.save(update_fields=['is_active'])

    logger.info('User account activated', extra={'user_id': user.id})
    
    return {'status': 'success', 'message': 'Account activated!'}


@router.post(
    '/login',
    auth=None,
    throttle=[
        LoginIPThrottle(settings.AUTH_LOGIN_IP_RATE),
        LoginIdentityThrottle(settings.AUTH_LOGIN_RATE),
    ],
    operation_id='login',
    url_name="token_obtain_pair",
    response={200: LoginResponse, 401: ErrorResponse},
)
def login(request, payload: LoginRequest):
    require_csrf(request)
    user = authenticate(request, username=payload.username, password=payload.password)
    if user is None:
        logger.warning('Failed login attempt', extra={'username': payload.username})
        
        raise_api_error(HTTPStatus.FORBIDDEN, 'No active account found with the given credentials.')

    refresh = RefreshToken.for_user(user)

    logger.info('User logged in', extra={'user_id': user.id})

    return auth_response(
        request,
        {'authenticated': True, 'onboarding_required': user.needs_onboarding},
        access_token=str(refresh.access_token),
        refresh_token=str(refresh),
    )


@router.post(
    '/token/refresh',
    auth=None,
    operation_id='refreshToken',
    url_name="token_refresh",
    response={200: TokenRefreshResponse, 401: ErrorResponse},
)
def refresh_token(request):
    require_csrf(request)
    token = request.COOKIES.get(settings.JWT_REFRESH_COOKIE_NAME)
    if not token:
        raise_api_error(HTTPStatus.UNAUTHORIZED, 'Refresh token is missing or expired.')
    try:
        refresh = RefreshToken(token)
        return auth_response(
            request,
            {'authenticated': True},
            access_token=str(refresh.access_token),
        )
    except TokenError:
        raise_api_error(
            HTTPStatus.UNAUTHORIZED,
            "Token is invalid or expired."
        )


@router.post(
    '/google-login',
    auth=None,
    operation_id='googleAuth',
    url_name="google_login",
    response={200: GoogleAuthResponse, 400: ErrorResponse},
)
async def google_auth(request, payload: GoogleAuthRequest):
    require_csrf(request)
    from google.auth.transport import requests as google_requests
    from google.oauth2 import id_token as google_id_token

    try:
        # Signature verification fetches Google's certs over the network.
        info = await sync_to_async(google_id_token.verify_oauth2_token)(
            payload.id_token,
            google_requests.Request(),
            settings.GOOGLE_OAUTH_CLIENT_ID,
        )
    except ValueError:
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            "Google authentication failed. Please try again.",
        )

    email = info.get('email')
    if not email or not info.get('email_verified', False):
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            'Google account email is not verified.'
        )

    user = await sync_to_async(User.objects.filter(email__iexact=email).first)()
    is_new_user = user is None

    if user is None:
        base = email.split('@')[0]
        username, suffix = base, 1
        while await sync_to_async(User.objects.filter(username__iexact=username).exists)():
            username = f'{base}{suffix}'
            suffix += 1
        user = User(username=username, email=email, full_name=info.get('name', ''), needs_onboarding=True, is_active=True)
        user.set_unusable_password()
        await sync_to_async(user.save)()
    elif not user.is_active:
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            'This account is inactive.'
        )

    refresh = await sync_to_async(RefreshToken.for_user)(user)

    logger.info(
        'User authenticated with Google',
        extra={
            'user_id': user.id,
            'new_user': is_new_user
        }
    )
    user = await sync_to_async(User.objects.prefetch_related('teams').get)(pk=user.pk)

    return auth_response(
        request,
        {
            'user': _user_response_data(user, request),
            'onboarding_required': user.needs_onboarding,
        },
        access_token=str(refresh.access_token),
        refresh_token=str(refresh),
    )


# --------------------------------------------------------------------------
# Current user profile
# --------------------------------------------------------------------------

@router.get(
    '/profile',
    auth=JWTAuth(),
    operation_id='getUserProfile',
    url_name="profile",
    response={200: GetUserProfileResponse, 401: ErrorResponse},
)
def get_user_profile(request):
    # JWTAuth already loaded this user row onto request.user, so re-fetching it
    # just to attach a teams prefetch would be a second identical SELECT.
    # _user_response_data fetches the teams itself via the public relation, so
    # this stays at one user SELECT + one teams SELECT.
    return _user_response_data(request.user, request)

@router.patch(
    '/profile',
    auth=JWTAuth(),
    operation_id='updateUserProfile',
    url_name="profile",
    response={200: UpdateUserProfileResponse, 400: ErrorResponse, 401: ErrorResponse},
)
def update_user_profile(request, payload: UserUpdateRequest):
    user = request.user
    data = payload.model_dump(exclude_unset=True)

    profile_errors = {}
    for field, max_length in (('full_name', 255), ('city', 100)):
        if field not in data:
            continue
        value = data[field]
        if value is None or not value.strip():
            profile_errors[field] = 'This field cannot be empty.'
        elif len(value) > max_length:
            profile_errors[field] = f'Ensure this field has no more than {max_length} characters.'
        else:
            data[field] = value.strip()

    if 'phone' in data:
        phone = data['phone']
        if phone is None or not phone.strip():
            profile_errors['phone'] = 'Enter a valid phone number.'
        elif len(phone.strip()) > 20:
            profile_errors['phone'] = 'Ensure this field has no more than 20 characters.'
        else:
            phone = phone.strip()
            try:
                parsed_phone = phonenumbers.parse(phone, 'UA')
            except phonenumbers.NumberParseException:
                profile_errors['phone'] = 'Enter a valid phone number.'
            else:
                if parsed_phone.country_code != 380 or not phonenumbers.is_valid_number(parsed_phone):
                    profile_errors['phone'] = 'Enter a valid Ukrainian phone number.'
                else:
                    data['phone'] = phonenumbers.format_number(
                        parsed_phone,
                        phonenumbers.PhoneNumberFormat.E164,
                    )

    if profile_errors:
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Validation failed.', profile_errors)

    if "role" in data:
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            "Role cannot be changed."
        )

    password = data.pop("password", None)

    if (
        user.needs_onboarding
        and not user.has_usable_password()
        and not password
    ):
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            "Please set a password to complete Google registration."
        )
    

    if password:
        if not (
            user.needs_onboarding
            and not user.has_usable_password()
        ):
            raise_api_error(
                HTTPStatus.BAD_REQUEST,
                "Password can only be set during onboarding."
            )

        _check_password_or_400(password, user)

    for field, value in data.items():
        setattr(user, field, value)

    if password:
        user.set_password(password)

    completed_onboarding = (
        user.needs_onboarding
        and user.role
        and user.full_name
        and user.phone
        and user.city
        and user.has_usable_password()
    )

    if completed_onboarding:
        logger.info('User onboarding completed', extra={'user_id': user.id})
        user.needs_onboarding = False

    update_fields = list(data.keys())

    if password:
        update_fields.append("password")

    if user.needs_onboarding is False:
        update_fields.append("needs_onboarding")

    if update_fields:
        unique_fields = list(set(update_fields))
        user.save(update_fields=unique_fields)
        logger.info(
            'User profile updated',
            extra={
                'user_id': user.id,
                'fields': unique_fields,
            }
        )

    response_user = User.objects.prefetch_related('teams').get(pk=user.pk)
    return _user_response_data(response_user, request)


@router.delete(
    '/profile',
    auth=JWTAuth(),
    operation_id='deleteUserProfile',
    url_name="profile",
    response={204: None, 400: ErrorResponse, 401: ErrorResponse},
)
@transaction.atomic
def delete_user_profile(request):
    requesting_user = request.auth

    if is_platform_admin(requesting_user):
        active_admin_ids = list(
            User.objects.select_for_update()
            .filter(is_active=True)
            .filter(Q(role='admin') | Q(is_superuser=True))
            .order_by('pk')
            .values_list('pk', flat=True)
        )
        if requesting_user.pk in active_admin_ids and len(active_admin_ids) <= 1:
            raise_api_error(
                HTTPStatus.BAD_REQUEST,
                'The last active platform administrator cannot delete their account.',
            )

    user = User.objects.select_for_update().get(pk=requesting_user.pk)
    captains_active_tournament = Team.objects.filter(
        captain=user,
        tournament_registrations__is_active=True,
        tournament_registrations__tournament__status__in=(
            Tournament.STATUS_REGISTRATION,
            Tournament.STATUS_RUNNING,
        ),
    ).exists()
    if captains_active_tournament:
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            'Account deletion is unavailable while you captain a team in an active tournament. '
            'Contact an administrator to transfer the team.',
        )

    user_id = user.pk
    if user.avatar:
        user.avatar.delete(save=False)
    user.username = f'deleted-user-{user_id}'
    user.email = f'deleted-user-{user_id}@deleted.invalid'
    user.first_name = ''
    user.last_name = ''
    user.full_name = 'Deleted user'
    user.phone = ''
    user.city = ''
    user.google_calendar_token = None
    user.google_calendar_connected = False
    user.needs_onboarding = False
    user.is_active = False
    user.is_staff = False
    user.is_superuser = False
    user.last_login = None
    user.set_unusable_password()
    user.save(update_fields=[
        'username', 'email', 'first_name', 'last_name', 'full_name', 'phone', 'city',
        'avatar', 'google_calendar_token', 'google_calendar_connected', 'needs_onboarding',
        'is_active', 'is_staff', 'is_superuser', 'last_login', 'password',
    ])

    logger.info('User account anonymized and deactivated', extra={'user_id': user_id})

    return 204, None


@router.patch(
    '/profile/avatar',
    auth=JWTAuth(),
    operation_id='updateUserAvatar',
    url_name="profile_avatar",
    response={200: UserAvatarResponse, 400: ErrorResponse, 401: ErrorResponse},
)
def update_user_avatar(request, avatar: UploadedFile = File(...)):
    cleaned_avatar, error = validate_and_clean_image(avatar, max_size_bytes=5 * 1024 * 1024)
    if error:
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            error,
        )

    user = request.user
    try:
        user.avatar = cleaned_avatar
        user.save(update_fields=['avatar'])
    finally:
        cleaned_avatar.close()
    
    logger.info('User avatar updated', extra={
        'user_id': user.id
    })

    return {'avatar': absolute_media_url(user.avatar, {'request': request}) or ''}


@router.delete(
    '/profile/avatar',
    auth=JWTAuth(),
    operation_id='deleteUserAvatar',
    url_name="profile_avatar",
    response={204: None, 401: ErrorResponse},
)
def delete_user_avatar(request):
    user = request.user
    if user.avatar:
        user.avatar.delete(save=False)
        user.avatar = None
        user.save(update_fields=['avatar'])

        logger.info('User avatar deleted', extra={
            'user_id': user.id
        })

    return 204, None


# --------------------------------------------------------------------------
# Google Calendar
# --------------------------------------------------------------------------

@router.get(
    '/google-calendar/status',
    auth=JWTAuth(),
    operation_id='getGoogleCalendarStatus',
    url_name="google_calendar_status",
    response={200: GoogleCalendarStatusResponse, 401: ErrorResponse},
)
def get_google_calendar_status(request):
    return {'connected': request.user.google_calendar_connected}


@router.post(
    '/google-calendar/connect',
    auth=JWTAuth(),
    operation_id='connectGoogleCalendar',
    url_name="google_calendar_connect",
    response={200: GoogleCalendarConnectResponse, 401: ErrorResponse, 503: ErrorResponse},
)
def connect_google_calendar(request):
    if not settings.GOOGLE_OAUTH_CLIENT_SECRET:
        raise_api_error(HTTPStatus.SERVICE_UNAVAILABLE, 'Google Calendar integration is not configured.')

    code_verifier = generate_code_verifier()
    params = {
        'client_id': settings.GOOGLE_OAUTH_CLIENT_ID,
        'redirect_uri': settings.GOOGLE_CALENDAR_REDIRECT_URI,
        'response_type': 'code',
        'scope': ' '.join(SCOPES),
        'access_type': 'offline',
        'prompt': 'consent',
        'code_challenge': generate_code_challenge(code_verifier),
        'code_challenge_method': 'S256',
    }

    request.user.google_calendar_token = {'_code_verifier': code_verifier}
    request.user.save(update_fields=['google_calendar_token'])
 
    logger.info('Google Calendar authorization started', extra={'user_id': request.user.id})
 
    return {'auth_url': f'{GOOGLE_AUTH_URI}?{urlencode(params)}'}


@router.post(
    '/google-calendar/callback',
    auth=JWTAuth(),
    operation_id='callbackGoogleCalendar',
    url_name="google_calendar_callback",
    response={200: GoogleCalendarStatusResponse, 400: ErrorResponse, 401: ErrorResponse, 503: ErrorResponse},
)
async def callback_google_calendar(request, payload: GoogleCalendarCallbackRequest):
    try:
        code_verifier = (request.user.google_calendar_token or {}).get('_code_verifier')
        async with httpx.AsyncClient() as client:
            token_response = await client.post(
                GOOGLE_TOKEN_URI,
                data={
                    'code': payload.code,
                    'client_id': settings.GOOGLE_OAUTH_CLIENT_ID,
                    'client_secret': settings.GOOGLE_OAUTH_CLIENT_SECRET,
                    'redirect_uri': settings.GOOGLE_CALENDAR_REDIRECT_URI,
                    'grant_type': 'authorization_code',
                    'code_verifier': code_verifier,
                },
            )
        if token_response.status_code != 200:
            raise_api_error(HTTPStatus.BAD_REQUEST,  "Authentication failed. Please try again.")

        tokens = token_response.json()
        user = request.user
        user.google_calendar_token = {
            'token': tokens.get('access_token'),
            'refresh_token': tokens.get('refresh_token'),
        }
        user.google_calendar_connected = True
        await sync_to_async(user.save)(update_fields=['google_calendar_token', 'google_calendar_connected'])

        # Full calendar sync runs in the background (Celery retries on failure)
        # instead of blocking the request with N Google API calls.
        sync_google_calendar_task.delay(user.id)

        return {'connected': True}
    except HttpError:
        raise
    except Exception as exc:
        logger.exception('Unexpected Google Calendar connection error', extra={'user_id': request.user.id})
        raise raise_api_error(HTTPStatus.BAD_REQUEST, "Failed to connect Google Calendar. Please try again.",) from exc


@router.post(
    '/google-calendar/disconnect',
    auth=JWTAuth(),
    operation_id='disconnectGoogleCalendar',
    url_name="google_calendar_disconnect",
    response={200: GoogleCalendarStatusResponse, 401: ErrorResponse},
)
def disconnect_google_calendar(request):
    user = request.user
    user.google_calendar_token = None
    user.google_calendar_connected = False
    user.save(update_fields=['google_calendar_token', 'google_calendar_connected'])

    logger.info('Google Calendar disconnected', extra={'user_id': user.id})

    return {'connected': False}


# --------------------------------------------------------------------------
# Users
# --------------------------------------------------------------------------

@router.get(
    '/users',
    auth=JWTAuth(),
    operation_id='listUsers',
    url_name="users",
    response={200: list[TeamUserListResponse | PublicUserResponse], 401: ErrorResponse},
)
@paginate(APIPageNumberPagination)
def list_users(request, filters: UserListFilters = Query(...)):
    is_admin = is_platform_admin(request.auth)
    queryset = User.objects.filter(role='team', is_superuser=False).order_by('id')
    search = (filters.search or '').strip()
    if search:
        search_filter = Q(username__icontains=search)
        if is_admin:
            search_filter |= Q(email__icontains=search) | Q(full_name__icontains=search)
        queryset = queryset.filter(search_filter)
    users = list(queryset)
    serializer = _team_user_list_data if is_admin else _public_user_data
    return [serializer(user, request) for user in users]


@router.get(
    '/admin/users',
    auth=JWTAuth(),
    operation_id='listAdminUsers',
    response={200: list[AdminUserResponse], 401: ErrorResponse, 403: ErrorResponse},
)
@paginate(APIPageNumberPagination)
def list_admin_users(request, filters: UserListFilters = Query(...)):
    if not is_platform_admin(request.auth):
        raise_api_error(HTTPStatus.FORBIDDEN, 'Only platform admins can manage users.')
    queryset = User.objects.filter(is_superuser=False).order_by('id')
    search = (filters.search or '').strip()
    if search:
        queryset = queryset.filter(
            Q(username__icontains=search)
            | Q(full_name__icontains=search)
            | Q(email__icontains=search)
        )
    return queryset.values(
        'id', 'username', 'email', 'full_name', 'role', 'is_active'
    )


@router.patch(
    '/admin/users/{int:pk}',
    auth=JWTAuth(),
    operation_id='updateAdminUser',
    response={200: AdminUserResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
def update_admin_user(request, pk: int, payload: AdminUserUpdateRequest):
    if not is_platform_admin(request.auth):
        raise_api_error(HTTPStatus.FORBIDDEN, 'Only platform admins can manage users.')

    user = get_object_or_404(User.objects.filter(is_superuser=False), pk=pk)
    data = payload.model_dump(exclude_unset=True, exclude_none=True)
    if not data:
        return user
    requested_role = data.get('role', user.role)
    if hasattr(requested_role, 'value'):
        requested_role = requested_role.value
    if requested_role != user.role and user.role == 'team' and requested_role != 'team':
        has_active_team_registration = Team.objects.filter(
            Q(captain_id=user.id) | Q(team_members__user_id=user.id),
            tournament_registrations__is_active=True,
        ).exists()
        if has_active_team_registration:
            raise_api_error(
                HTTPStatus.BAD_REQUEST,
                'Cannot change this user from team while they belong to a team with an active tournament registration.',
            )
    if requested_role != user.role and user.role == 'jury' and requested_role != 'jury':
        has_pending_jury_assignments = JuryAssignment.objects.filter(
            jury_id=user.id,
            evaluation__isnull=True,
        ).exists()
        if has_pending_jury_assignments:
            raise_api_error(
                HTTPStatus.BAD_REQUEST,
                'Cannot change this user from jury while they have unevaluated assignments.',
            )
    if user.id == request.auth.id and (
        data.get('role', user.role) != 'admin' or not data.get('is_active', user.is_active)
    ):
        raise_api_error(HTTPStatus.BAD_REQUEST, 'You cannot remove your own admin access.')

    if user.role == 'admin' and user.is_active and (
        data.get('role', user.role) != 'admin' or not data.get('is_active', user.is_active)
    ):
        has_another_active_admin = User.objects.filter(
            role='admin', is_active=True, is_superuser=False
        ).exclude(pk=user.pk).exists() or User.objects.filter(is_superuser=True, is_active=True).exists()
        if not has_another_active_admin:
            raise_api_error(HTTPStatus.BAD_REQUEST, 'At least one active platform admin must remain.')

    for field, value in data.items():
        setattr(user, field, value.value if hasattr(value, 'value') else value)
    user.save(update_fields=[*data.keys()])
    logger.info(
        'Admin updated user account',
        extra={
            'admin_user_id': request.auth.id,
            'target_user_id': user.id,
            'fields': sorted(data.keys()),
        },
    )
    return user


@router.get(
    '/users/{int:pk}',
    auth=JWTAuth(),
    operation_id='getUser',
    url_name="user_detail",
    response={200: GetUserResponse | PublicUserResponse, 401: ErrorResponse, 404: ErrorResponse},
)
def get_user(request, pk: int):
    user = get_object_or_404(
        User.objects.filter(is_active=True, is_superuser=False).prefetch_related('teams'),
        pk=pk,
    )
    if request.auth.id == user.id or is_platform_admin(request.auth):
        return _user_response_data(user, request)
    return _public_user_data(user, request)


@router.get(
    '/users/{int:pk}/tournaments-history',
    auth=JWTAuth(),
    operation_id='listUserTournamentHistory',
    url_name="user_tournaments_history",
    response={200: list[UserTournamentHistoryItemResponse], 401: ErrorResponse, 404: ErrorResponse},
)
@paginate(APIPageNumberPagination)
def list_user_tournament_history(request, pk: int):
    user = get_object_or_404(User.objects.filter(is_active=True, is_superuser=False), pk=pk)

    team_ids = set(TeamMember.objects.filter(user=user).values_list('team_id', flat=True)) | set(
        Team.objects.filter(captain=user).values_list('id', flat=True)
    )
    if not team_ids:
        return []

    registrations = (
        TournamentTeamRegistration.objects.select_related('tournament', 'team')
        .filter(
            team_id__in=team_ids,
            tournament__status=Tournament.STATUS_FINISHED,
        )
        .order_by('-tournament__end_date', '-created_at', '-id')
    )

    by_tournament: dict[int, TournamentTeamRegistration] = {}
    registrations = list(registrations)
    for registration in registrations:
        by_tournament.setdefault(registration.tournament_id, registration)

    if not by_tournament:
        return []

    standings = LeaderboardEntry.objects.filter(
        round__isnull=True,
        tournament_id__in=by_tournament.keys(),
        team_id__in=[registration.team_id for registration in by_tournament.values()],
    ).values('tournament_id', 'team_id', 'rank', 'total_score')
    standings_map = {(e['tournament_id'], e['team_id']): e for e in standings}

    ordered = sorted(
        by_tournament.values(),
        key=lambda reg: (reg.tournament.end_date, reg.tournament.created_at),
        reverse=True,
    )
    return [
        {
            'tournament_id': reg.tournament_id,
            'tournament_name': reg.tournament.name,
            'tournament_status': reg.tournament.status,
            'start_date': reg.tournament.start_date,
            'end_date': reg.tournament.end_date,
            'team': {'id': reg.team_id, 'name': reg.team.name},
            'team_registration_status': (
                'disqualified' if reg.is_disqualified else 'active' if reg.is_active else 'inactive'
            ),
            'final_rank': standings_map.get((reg.tournament_id, reg.team_id), {}).get('rank'),
            'final_score': standings_map.get((reg.tournament_id, reg.team_id), {}).get('total_score'),
        }
        for reg in ordered
    ]


# --------------------------------------------------------------------------
# Passwords
# --------------------------------------------------------------------------

@router.post(
    "/password-reset",
    auth=None,
    throttle=[
        PasswordResetIPThrottle(settings.AUTH_PASSWORD_RESET_IP_RATE),
        PasswordResetIdentityThrottle(settings.AUTH_PASSWORD_RESET_RATE),
    ],
    operation_id="requestPasswordReset",
    url_name="password_reset_request",
    response={200: PasswordResetRequestedResponse, 400: ErrorResponse},
)
def request_password_reset(request, payload: PasswordResetRequest):
    user = User.objects.filter(
        email__iexact=payload.email.strip(),
        is_active=True,
    ).first()

    if user:
        _send_link_email(
            user,
            "reset-password",
            "accounts/password_reset_email.html",
            "Password reset",
            "Follow the link to reset your password:",
        )

        logger.info('Password reset requested', extra={'user_id': user.id})

    return {'message': 'Password reset email sent successfully.'}


@router.get(
    '/password-reset/{uidb64}/{token}',
    auth=None,
    throttle=[
        PasswordResetConfirmIPThrottle(settings.AUTH_PASSWORD_RESET_CONFIRM_IP_RATE)
    ],
    operation_id='validatePasswordResetLink',
    url_name="password_reset_confirm",
    response={200: PasswordResetLinkValidationResponse, 400: ErrorResponse},
)
def validate_password_reset_link(request, uidb64: str, token: str):
    user = _get_user_by_uid(uidb64)
    if user is None or not default_token_generator.check_token(user, token):
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Password reset link is invalid or expired.')
    return {'message': 'Password reset link is valid.'}


@router.post(
    '/password-reset/{uidb64}/{token}',
    auth=None,
    throttle=[
        PasswordResetConfirmIPThrottle(settings.AUTH_PASSWORD_RESET_CONFIRM_IP_RATE)
    ],
    operation_id='confirmPasswordReset',
    url_name="password_reset_confirm",
    response={200: PasswordResetCompletedResponse, 400: ErrorResponse},
)
def confirm_password_reset(request, uidb64: str, token: str, payload: PasswordResetConfirmRequest):
    user = _get_user_by_uid(uidb64)
    if user is None or not default_token_generator.check_token(user, token):
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Password reset link is invalid or expired.')

    if payload.new_password != payload.confirm_password:
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Passwords do not match.')
    _check_password_or_400(payload.new_password, user)

    user.set_password(payload.new_password)
    with transaction.atomic():
        user.save(update_fields=['password'])
        _blacklist_user_refresh_tokens(user)

    logger.info('Password reset completed', extra={'user_id': user.id})
    
    return {'message': 'Password has been reset successfully.'}


@router.post(
    '/change-password',
    auth=JWTAuth(),
    throttle=[
        ChangePasswordUserThrottle(settings.AUTH_CHANGE_PASSWORD_USER_RATE),
        ChangePasswordIPThrottle(settings.AUTH_CHANGE_PASSWORD_IP_RATE),
    ],
    operation_id='changePassword',
    url_name="change_password",
    response={200: PasswordChangedResponse, 400: ErrorResponse, 401: ErrorResponse},
)
def change_password(request, payload: ChangePasswordRequest):
    user = request.user
    if not user.check_password(payload.current_password):
        logger.warning('Password change failed reason=incorrect_current_password', extra={
            'user_id': request.user.id,
            'reason': 'incorrect_current_password'
        })

        raise_api_error(HTTPStatus.BAD_REQUEST, 'Current password is incorrect.')
    if payload.new_password != payload.confirm_password:
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Passwords do not match.')
    _check_password_or_400(payload.new_password, user)

    user.set_password(payload.new_password)
    with transaction.atomic():
        user.save(update_fields=['password'])
        _blacklist_user_refresh_tokens(user)

    logger.info('Password changed', extra={'user_id': user.id})

    return {'message': 'Password changed successfully.'}


# --------------------------------------------------------------------------
# Role activation codes (admin only)
# --------------------------------------------------------------------------

@router.get(
    '/role-codes',
    auth=JWTAuth(),
    operation_id='listRoleActivationCodes',
    url_name="role_codes_admin",
    response={200: RoleActivationCodeListResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse},
)
def list_role_activation_codes(request, filters: RoleActivationCodeListFilters = Query(...)):
    require_permission(request, Permission.MANAGE_ROLE_CODES)

    queryset = RoleActivationCode.objects.select_related('created_by', 'used_by').order_by('-created_at')
    role = (filters.role or '').strip()
    if role:
        allowed_roles = {'jury', 'organizer', 'admin'}
        if role not in allowed_roles:
            raise_api_error(HTTPStatus.BAD_REQUEST, 'Invalid role filter.')
        queryset = queryset.filter(role=role)

    codes = list(queryset)
    return {
        'codes': [
            {
                'id': code.id,
                'code': code.code,
                'role': code.role,
                'is_used': code.is_used,
                'is_revoked': code.is_revoked,
                'created_at': code.created_at,
                'created_by': {'id': code.created_by_id, 'username': code.created_by.username} if code.created_by_id else None,
                'used_by': {'id': code.used_by_id, 'username': code.used_by.username} if code.used_by_id else None,
                'created_by_username': code.created_by.username if code.created_by_id else None,
                'used_by_username': code.used_by.username if code.used_by_id else None,
                'used_at': code.used_at,
            }
            for code in codes
        ],
        'active_counts': _active_counts(),
    }


@router.post(
    '/role-codes',
    auth=JWTAuth(),
    operation_id='generateRoleActivationCodes',
    url_name="role_codes_admin",
    response={201: RoleActivationCodeGenerateResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse},
)
def generate_role_activation_codes(request, payload: RoleActivationCodeGenerateRequest):
    require_permission(request, Permission.MANAGE_ROLE_CODES)

    with transaction.atomic():
        codes = [
            RoleActivationCode.objects.create(
                code=secrets.token_hex(8).upper(),
                role=payload.role,
                created_by=request.user,
            )
            for _ in range(payload.count)
        ]

    logger.info(
        'Role activation codes generated: admin_user_id=%s role=%s count=%s',
        extra={
            'user_id': request.user.id,
            'role': payload.role,
            'count': payload.count
        }
    )

    return 201, {
        'created': [
            {
                'id': code.id,
                'code': code.code,
                'role': code.role,
                'is_used': code.is_used,
                'is_revoked': code.is_revoked,
                'created_at': code.created_at,
                'created_by': {'id': code.created_by_id, 'username': code.created_by.username} if code.created_by_id else None,
                'used_by': None,
                'created_by_username': code.created_by.username if code.created_by_id else None,
                'used_by_username': None,
                'used_at': code.used_at,
            }
            for code in codes
        ],
        'active_counts': _active_counts(),
    }


@router.post(
    '/role-codes/{code_id}/revoke',
    auth=JWTAuth(),
    operation_id='revokeRoleActivationCode',
    response={200: RoleActivationCodeResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
def revoke_role_activation_code(request, code_id: int):
    require_permission(request, Permission.MANAGE_ROLE_CODES)

    with transaction.atomic():
        code = get_object_or_404(RoleActivationCode.objects.select_for_update(), id=code_id)
        if code.is_used:
            raise_api_error(HTTPStatus.BAD_REQUEST, 'Used activation codes cannot be revoked.')
        if not code.is_revoked:
            code.is_revoked = True
            code.save(update_fields=['is_revoked'])

    return {
        'id': code.id,
        'code': code.code,
        'role': code.role,
        'is_used': code.is_used,
        'is_revoked': code.is_revoked,
        'created_at': code.created_at,
        'created_by': {'id': code.created_by_id, 'username': code.created_by.username} if code.created_by_id else None,
        'used_by': {'id': code.used_by_id, 'username': code.used_by.username} if code.used_by_id else None,
        'created_by_username': code.created_by.username if code.created_by_id else None,
        'used_by_username': code.used_by.username if code.used_by_id else None,
        'used_at': code.used_at,
    }
