import logging
import re

from django.db import transaction
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from ninja import File, Router
from ninja.files import UploadedFile
from ninja.pagination import paginate
from backend.pagination import APIPageNumberPagination

from accounts.models import User
from backend.auth import JWTAuth
from backend.media import absolute_media_url
from backend.uploads import validate_and_clean_image
from backend.permissions import is_platform_admin
from notifications.models import Notification
from notifications.realtime import emit_read_status_changed, emit_unread_count_updated

from .models import Team, TeamInvitation, TeamJoinRequest, TeamMember
from backend.schemas import ErrorResponse
from backend.errors import raise_api_error
from http import HTTPStatus
from .schemas import (
    AcceptTeamInvitationResponse,
    AcceptTeamJoinRequestResponse,
    CreateTeamJoinRequestResponse,
    CreateTeamResponse,
    DeclineTeamInvitationResponse,
    DeclineTeamJoinRequestResponse,
    DeleteTeamBannerResponse,
    GetTeamResponse,
    InviteMemberRequest,
    InviteMemberResponse,
    LeaveTeamResponse,
    ListTeamsItemResponse,
    PagedAdminTeamsResponse,
    TeamBannerResponse,
    TeamCreateRequest,
    TeamInvitationInboxResponse,
    TeamInvitationResponse,
    TeamJoinRequestResponse,
    TeamMemberResponse,
    TeamUpdateRequest,
    UpdateTeamResponse,
)
from .services import assert_can_remove_member, assert_team_not_in_active_tournament
from .signals import (
    invitation_received,
    invitation_responded,
    join_request_received,
    join_request_responded,
    member_left,
    member_removed,
)

logger = logging.getLogger(__name__)

router = Router(tags=['teams'], auth=JWTAuth(),)

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def get_team_queryset():
    from tournaments.models import Tournament, TournamentTeamRegistration

    return (
        Team.objects.select_related('captain')
        .prefetch_related(
            'members',
            Prefetch(
                'invitations',
                queryset=TeamInvitation.objects.select_related('user', 'invited_by').order_by('-created_at'),
            ),
            Prefetch(
                'join_requests',
                queryset=TeamJoinRequest.objects.select_related('user', 'reviewed_by').order_by('-created_at'),
            ),
            Prefetch(
                'tournament_registrations',
                queryset=TournamentTeamRegistration.objects.filter(
                    is_active=True,
                    tournament__status__in=[Tournament.STATUS_REGISTRATION, Tournament.STATUS_RUNNING],
                ).select_related('tournament'),
                to_attr='_active_tournament_registrations',
            ),
        )
        .order_by('id')
    )


def is_team_member(team, user):
    if team.captain_id == user.id:
        return True
    return any(member.id == user.id for member in team.members.all())


def get_accessible_team(request, pk):
    team = get_object_or_404(get_team_queryset(), pk=pk)
    has_pending_invitation = TeamInvitation.objects.filter(
        team=team,
        user=request.auth,
        status=TeamInvitation.STATUS_INVITED,
    ).exists()
    if (
        team.is_public
        or is_team_member(team, request.auth)
        or has_pending_invitation
        or is_platform_admin(request.auth)
        or request.auth.role == 'organizer'
    ):
        return team
    logger.warning(
        'Access denied to private team',
        extra={'team_id': pk, 'user_id': request.auth.id},
    )
    raise_api_error(HTTPStatus.FORBIDDEN, 'You do not have access to this private team.')


def _team_response_data(team, request):
    members = team._prefetched_objects_cache.get('members', [])
    invitations = team._prefetched_objects_cache.get('invitations', [])
    join_requests = team._prefetched_objects_cache.get('join_requests', [])
    active_registrations = getattr(team, '_active_tournament_registrations', [])
    user = getattr(request, 'auth', None)
    user_id = getattr(user, 'id', None)
    member_ids = {member.id for member in members}
    is_member = user_id in member_ids or team.captain_id == user_id
    can_view_member_details = is_member or bool(
        user and (user.role in {'admin', 'organizer'} or is_platform_admin(user))
    )
    has_pending_invitation = any(
        invitation.user_id == user_id
        and invitation.status == TeamInvitation.STATUS_INVITED
        for invitation in invitations
    )
    has_pending_join_request = any(
        join_request.user_id == user_id
        and join_request.status == TeamJoinRequest.STATUS_PENDING
        for join_request in join_requests
    )
    invited_preview = has_pending_invitation and not is_member and not team.is_public
    visible_members = (
        [member for member in members if member.id == team.captain_id]
        if invited_preview
        else members
    )
    is_in_active_tournament = bool(active_registrations)
    can_request_to_join = bool(
        user_id is not None
        and team.is_public
        and not is_member
        and not has_pending_invitation
        and not has_pending_join_request
        and not is_in_active_tournament
    )

    return {
        'id': team.id,
        'name': team.name,
        'email': '' if invited_preview else team.email,
        'captain_id': team.captain_id,
        'is_public': team.is_public,
        'organization': '' if invited_preview else team.organization or '',
        'contact_telegram': '' if invited_preview else team.contact_telegram or '',
        'contact_discord': '' if invited_preview else team.contact_discord or '',
        'banner': None if invited_preview else absolute_media_url(team.banner, {'request': request}),
        'members_count': len(members),
        'members': [
            {
                'id': member.id,
                'username': member.username,
                **({'email': member.email, 'full_name': member.full_name} if can_view_member_details else {}),
                'role': member.role,
                'avatar': absolute_media_url(member.avatar, {'request': request}) or '',
            }
            for member in visible_members
        ],
        'is_member': is_member,
        'can_request_to_join': can_request_to_join,
        'is_in_active_tournament': False if invited_preview else is_in_active_tournament,
        'is_invited': invited_preview,
    }


def _member_response_data(user, request, *, include_private=True):
    data = {
        'id': user.id,
        'username': user.username,
        'role': user.role,
        'avatar': absolute_media_url(user.avatar, {'request': request}) or '',
    }
    if include_private:
        data.update(email=user.email, full_name=user.full_name)
    return data


def assert_can_create_team(user):
    if is_platform_admin(user) or user.role != 'team':
        logger.warning(
            'Team creation not permitted',
            extra={'user_id': user.id, 'role': user.role},
        )
        raise_api_error(HTTPStatus.FORBIDDEN, 'You do not have permission to create a team.')


def normalize_telegram(value: str) -> str:
    normalized = value.strip().lstrip('@')
    if not normalized:
        return ''
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{4,31}', normalized):
        logger.warning('Invalid telegram username format')
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            'Telegram username must be 5-32 chars, start with a letter, and contain only letters, digits, or _.',
        )
    return normalized


def normalize_discord(value: str) -> str:
    normalized = value.strip().lstrip('@')
    if not normalized:
        return ''
    if not re.fullmatch(r'(?=.{2,32}$)[A-Za-z0-9._]+(?:#[0-9]{4})?', normalized):
        logger.warning('Invalid discord username format')
        raise_api_error(
            HTTPStatus.BAD_REQUEST,
            'Discord username must be 2-32 chars and may contain letters, digits, ".", "_" and optional #1234.',
        )
    return normalized


def validate_member_ids(value):
    if not value:
        return []
    unique_ids = sorted(set(value))
    existing_ids = set(User.objects.filter(id__in=unique_ids).values_list('id', flat=True))
    missing_ids = [user_id for user_id in unique_ids if user_id not in existing_ids]
    if missing_ids:
        logger.warning('Unknown member IDs', extra={'missing_ids': missing_ids})
        raise_api_error(HTTPStatus.BAD_REQUEST, f'Users not found: {missing_ids}')
    return unique_ids


def clear_invitation_states_for_member(*, team, user=None, user_id=None):
    target_user_id = user_id or getattr(user, 'id', None)
    if not target_user_id:
        return
    deleted, _ = TeamInvitation.objects.filter(team=team, user_id=target_user_id).delete()
    logger.debug(
        'Cleared invitations',
        extra={'team_id': team.id, 'user_id': target_user_id, 'deleted_count': deleted},
    )


def clear_join_request_states_for_member(*, team, user=None, user_id=None):
    target_user_id = user_id or getattr(user, 'id', None)
    if not target_user_id:
        return
    deleted, _ = TeamJoinRequest.objects.filter(team=team, user_id=target_user_id).delete()
    logger.debug(
        'Cleared join requests',
        extra={'team_id': team.id, 'user_id': target_user_id, 'deleted_count': deleted},
    )


def invite_user_to_team(*, team, user, invited_by):
    """Invite a user to a team.

    Returns (invitation, newly_invited). A pending join request is accepted and
    adds the user as a member instead of creating an invitation; in that case the
    return value is (None, False). newly_invited is True when a user becomes
    invited (new invitation or reopened invitation).
    Returns (None, False) if the user is already a member.
    """
    assert_team_not_in_active_tournament(team)

    if TeamMember.objects.filter(team=team, user=user).exists():
        logger.debug(
            'Invite skipped, already a member',
            extra={'team_id': team.id, 'user_id': user.id},
        )
        return None, False

    accepted_requests = []
    with transaction.atomic():
        pending_requests = list(
            TeamJoinRequest.objects.select_for_update().filter(
                team=team,
                user=user,
                status=TeamJoinRequest.STATUS_PENDING,
            )
        )
        if pending_requests:
            now = timezone.now()
            TeamMember.objects.get_or_create(team=team, user=user)
            for join_request in pending_requests:
                join_request.status = TeamJoinRequest.STATUS_ACCEPTED
                join_request.reviewed_by = invited_by
                join_request.reviewed_at = now
                join_request.save(update_fields=['status', 'reviewed_by', 'reviewed_at', 'updated_at'])
                accepted_requests.append(join_request)
            clear_invitation_states_for_member(team=team, user=user)

        if accepted_requests:
            invitation = None
            created = False
        else:
            invitation = (
                TeamInvitation.objects.select_for_update()
                .filter(team=team, user=user)
                .order_by('-created_at', '-id')
                .first()
            )

            if invitation is None:
                invitation = TeamInvitation.objects.create(
                    team=team,
                    user=user,
                    invited_by=invited_by,
                    status=TeamInvitation.STATUS_INVITED,
                )
                created = True
            elif invitation.status == TeamInvitation.STATUS_INVITED:
                # Already pending: nothing new to notify about.
                created = False
            else:
                # Previously accepted/declined: re-open the same invitation.
                invitation.status = TeamInvitation.STATUS_INVITED
                invitation.responded_at = None
                invitation.invited_by = invited_by
                invitation.save(update_fields=['status', 'responded_at', 'invited_by', 'updated_at'])
                created = True

    for join_request in accepted_requests:
        transaction.on_commit(
            lambda join_request=join_request: join_request_responded.send(
                sender=invite_user_to_team,
                join_request=join_request,
            )
        )

    logger.info(
        'User invited to or joined team',
        extra={
            'team_id': team.id,
            'user_id': user.id,
            'invited_by': invited_by.id,
            'invitation_id': invitation.id if invitation else None,
            'newly_invited': created,
            'auto_accepted_requests': len(accepted_requests),
        },
    )

    return invitation, created


# --------------------------------------------------------------------------
# Teams
# --------------------------------------------------------------------------

@router.get(
    '/',
    operation_id='listTeams',
    url_name='teams',
    response={200: list[ListTeamsItemResponse], 401: ErrorResponse},
)
@paginate(APIPageNumberPagination)
def list_teams(request):
    user = request.auth
    logger.debug('Listing teams', extra={'user_id': user.id})
    queryset = get_team_queryset()
    if not is_platform_admin(user):
        queryset = queryset.filter(
            Q(is_public=True) | Q(captain_id=user.id) | Q(team_members__user_id=user.id)
        ).distinct()

    teams = list(queryset)
    return [_team_response_data(team, request) for team in teams]


@router.get(
    '/admin',
    operation_id='listAdminTeams',
    response={200: PagedAdminTeamsResponse, 401: ErrorResponse, 403: ErrorResponse},
)
def list_admin_teams(request, search: str | None = None, page: int = 1, page_size: int = 20):
    if not is_platform_admin(request.auth):
        raise_api_error(HTTPStatus.FORBIDDEN, 'Only platform admins can manage teams.')

    queryset = get_team_queryset()
    search = (search or '').strip()
    if search:
        queryset = queryset.filter(
            Q(name__icontains=search)
            | Q(email__icontains=search)
            | Q(captain__username__icontains=search)
        )

    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)
    count = queryset.count()
    start = (page - 1) * page_size
    teams = list(queryset.order_by('id')[start : start + page_size])
    items = []
    for team in teams:
        item = _team_response_data(team, request)
        item['captain_username'] = team.captain.username
        registrations = getattr(team, '_active_tournament_registrations', [])
        item['active_tournament_name'] = registrations[0].tournament.name if registrations else None
        items.append(item)
    return {'items': items, 'count': count}


@router.post(
    '/',
    operation_id='createTeam',
    url_name='listTeams',
    response={201: CreateTeamResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse},
)
def create_team(request, payload: TeamCreateRequest):
    user = request.auth
    logger.info(
        'Creating team',
        extra={'team_name': payload.name, 'user_id': user.id},
    )
    assert_can_create_team(user)

    if Team.objects.filter(name=payload.name).exists():
        logger.warning(
            'Team creation rejected, name taken',
            extra={'team_name': payload.name, 'user_id': user.id},
        )
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Team with this name already exists.')

    contact_telegram = normalize_telegram(payload.contact_telegram)
    contact_discord = normalize_discord(payload.contact_discord)
    member_ids = validate_member_ids(payload.member_ids)
    new_invitations = []

    with transaction.atomic():
        team = Team.objects.create(
            captain=user,
            name=payload.name,
            email=payload.email,
            is_public=payload.is_public,
            organization=payload.organization,
            age_category=payload.age_category,
            contact_telegram=contact_telegram,
            contact_discord=contact_discord,
        )
        TeamMember.objects.get_or_create(team=team, user=user)

        for invited_user in User.objects.filter(id__in=member_ids).exclude(id=user.id):
            invitation, newly_invited = invite_user_to_team(team=team, user=invited_user, invited_by=user)
            if invitation and newly_invited:
                new_invitations.append(invitation)

    for invitation in new_invitations:
        invitation_received.send(sender=create_team, invitation=invitation)

    logger.info(
        'Team created',
        extra={
            'team_id': team.id,
            'captain_id': user.id,
            'is_public': team.is_public,
            'invited_count': len(member_ids),
        },
    )

    team = get_object_or_404(get_team_queryset(), pk=team.pk)
    return 201, _team_response_data(team, request)


@router.get(
    '/{int:pk}',
    operation_id='getTeam',
    url_name='team_detail',
    response={200: GetTeamResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
def get_team(request, pk: int):
    logger.debug('Fetching team', extra={'team_id': pk, 'user_id': request.auth.id})
    team = get_accessible_team(request, pk)
    return _team_response_data(team, request)


def apply_team_update(request, pk: int, payload: TeamUpdateRequest):
    team = get_accessible_team(request, pk)
    is_admin = is_platform_admin(request.auth)
    if team.captain_id != request.auth.id and not is_admin:
        logger.warning(
            'Team update rejected, not captain',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(403, 'Only captain can modify this team.')

    data = payload.model_dump(exclude_unset=True, exclude_none=True)
    member_ids = data.pop('member_ids', None)
    logger.info(
        'Updating team',
        extra={
            'team_id': pk,
            'user_id': request.auth.id,
            'fields': sorted(data.keys()),
            'invite_members': member_ids is not None,
        },
    )

    if ('name' in data or 'is_public' in data) and not is_admin:
        assert_team_not_in_active_tournament(team)

    if 'contact_telegram' in data:
        data['contact_telegram'] = normalize_telegram(data['contact_telegram'])
    if 'contact_discord' in data:
        data['contact_discord'] = normalize_discord(data['contact_discord'])
    if member_ids is not None:
        member_ids = validate_member_ids(member_ids)

    new_invitations = []

    with transaction.atomic():
        for field, value in data.items():
            setattr(team, field, value)
        team.save()

        if member_ids is not None:
            for invited_user in User.objects.filter(id__in=member_ids).exclude(id=team.captain_id):
                invitation, newly_invited = invite_user_to_team(team=team, user=invited_user, invited_by=request.auth)
                if invitation and newly_invited:
                    new_invitations.append(invitation)

    for invitation in new_invitations:
        invitation_received.send(sender=apply_team_update, invitation=invitation)

    logger.info('Team updated', extra={'team_id': team.id, 'user_id': request.auth.id})

    team = get_object_or_404(get_team_queryset(), pk=team.pk)
    return _team_response_data(team, request)

@router.patch(
    '/{int:pk}',
    operation_id='updateTeam',
    url_name='team_detail',
    response={200: UpdateTeamResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
def update_team(request, pk: int, payload: TeamUpdateRequest):
    return apply_team_update(request, pk, payload)


@router.delete(
    '/{int:pk}',
    operation_id='deleteTeam',
    url_name='team_detail',
    response={
        204: None,
        400: ErrorResponse,
        401: ErrorResponse,
        403: ErrorResponse,
        404: ErrorResponse,
    },
)
def delete_team(request, pk: int):
    team = get_accessible_team(request, pk)
    is_admin = is_platform_admin(request.auth)
    if team.captain_id != request.auth.id and not is_admin:
        logger.warning(
            'Team delete rejected, not captain',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.FORBIDDEN, 'Only captain can modify this team.')
    assert_team_not_in_active_tournament(team)
    team.delete()
    logger.info('Team deleted', extra={'team_id': pk, 'user_id': request.auth.id})
    return 204, None


# --------------------------------------------------------------------------
# Banner
# --------------------------------------------------------------------------

def apply_banner_upload(request, pk: int, banner: UploadedFile):
    team = get_accessible_team(request, pk)
    if team.captain_id != request.auth.id:
        logger.warning(
            'Banner upload rejected, not captain',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.FORBIDDEN, 'Only captain can modify this team banner.')
    cleaned_banner, error = validate_and_clean_image(banner, max_size_bytes=5 * 1024 * 1024)
    if error:
        logger.warning(
            'Banner upload rejected, not an image',
            extra={
                'team_id': pk,
                'user_id': request.auth.id,
                'content_type': banner.content_type,
            },
        )
        raise_api_error(HTTPStatus.BAD_REQUEST, error)

    try:
        team.banner = cleaned_banner
        team.save(update_fields=['banner'])
    finally:
        cleaned_banner.close()
    team.refresh_from_db()
    logger.info(
        'Team banner updated',
        extra={
            'team_id': pk,
            'user_id': request.auth.id,
            'file_name': banner.name,
            'file_size': banner.size,
        },
    )
    return {'banner': absolute_media_url(team.banner, {'request': request})}


@router.patch(
    '/{int:pk}/banner',
    operation_id='teamBannerUpdate',
    url_name='team_banner',
    response={200: TeamBannerResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
def update_team_banner(request, pk: int, banner: UploadedFile = File(...)):
    return apply_banner_upload(request, pk, banner)


@router.delete(
    '/{int:pk}/banner',
    operation_id='deleteTeamBanner',
    url_name='team_banner',
    response={200: DeleteTeamBannerResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
def delete_team_banner(request, pk: int):
    team = get_accessible_team(request, pk)
    if team.captain_id != request.auth.id:
        logger.warning(
            'Banner delete rejected, not captain',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.FORBIDDEN, 'Only captain can modify this team banner.')

    if team.banner:
        team.banner.delete(save=False)
        team.banner = None
        team.save(update_fields=['banner'])
        logger.info('Team banner deleted', extra={'team_id': pk, 'user_id': request.auth.id})
    return _team_response_data(team, request)


# --------------------------------------------------------------------------
# Members
# --------------------------------------------------------------------------

@router.get(
    '/{int:pk}/members',
    operation_id='listTeamMembers',
    url_name='team_member_list',
    response={
        200: list[TeamMemberResponse],
        401: ErrorResponse,
        403: ErrorResponse,
        404: ErrorResponse,
    },
    exclude_none=True,
)
def list_team_members(request, pk: int):
    team = get_accessible_team(request, pk)
    members = team._prefetched_objects_cache.get('members', [])
    logger.debug(
        'Listing team members',
        extra={'team_id': pk, 'user_id': request.auth.id},
    )
    can_view_member_details = (
        is_team_member(team, request.auth)
        or request.auth.role in {'admin', 'organizer'}
        or is_platform_admin(request.auth)
    )
    is_private_invitee = (
        not team.is_public
        and not is_team_member(team, request.auth)
        and TeamInvitation.objects.filter(
            team=team,
            user=request.auth,
            status=TeamInvitation.STATUS_INVITED,
        ).exists()
    )
    if is_private_invitee:
        members = [member for member in members if member.id == team.captain_id]
    return [
        _member_response_data(member, request, include_private=can_view_member_details)
        for member in members
    ]


@router.post(
    '/{int:pk}/members/invite',
    operation_id='inviteMemberToTeam',
    url_name='team_members',
    response={200: InviteMemberResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
def invite_member_to_team(request, pk: int, payload: InviteMemberRequest):
    team = get_object_or_404(get_team_queryset(), pk=pk)
    if team.captain_id != request.auth.id:
        logger.warning(
            'Invite rejected, not captain',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(403, 'Only captain can manage members.')

    logger.info(
        'Invite requested',
        extra={
            'team_id': pk,
            'target_user_id': payload.user_id,
            'user_id': request.auth.id,
        },
    )
    assert_team_not_in_active_tournament(team)

    if not payload.user_id:
        logger.warning('Invite rejected, missing user_id', extra={'team_id': pk})
        raise_api_error(HTTPStatus.BAD_REQUEST, 'user_id is required.')

    user = get_object_or_404(User, id=payload.user_id)
    if user.id == team.captain_id:
        logger.warning(
            'Invite rejected, target is captain',
            extra={'team_id': pk, 'target_user_id': user.id},
        )
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Captain is already on the team.')

    if TeamMember.objects.filter(team=team, user=user).exists():
        logger.warning(
            'Invite rejected, already a member',
            extra={'team_id': pk, 'target_user_id': user.id},
        )
        raise_api_error(HTTPStatus.BAD_REQUEST, 'User is already a team member.')

    invitation, created = invite_user_to_team(team=team, user=user, invited_by=request.auth)
    if not invitation and not TeamMember.objects.filter(team=team, user=user).exists():
        logger.warning('Invite failed', extra={'team_id': pk, 'target_user_id': user.id})
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Unable to invite this user.')

    if created:
        invitation_received.send(sender=invite_member_to_team, invitation=invitation)
    else:
        logger.debug(
            'Invite already pending, no notification sent',
            extra={'team_id': pk, 'target_user_id': user.id},
        )

    team = get_object_or_404(get_team_queryset(), pk=pk)
    return _team_response_data(team, request)


@router.delete(
    '/{int:pk}/members/{int:user_id}',
    operation_id='removeMemberFromTeam',
    url_name='team_member_detail',
    response={204: None, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
def remove_member_from_team(request, pk: int, user_id: int):
    team = get_object_or_404(get_team_queryset(), pk=pk)
    if team.captain_id != request.auth.id:
        logger.warning(
            'Member removal rejected, not captain',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.FORBIDDEN, 'Only captain can manage members.')

    logger.info(
        'Removing member',
        extra={'team_id': pk, 'target_user_id': user_id, 'user_id': request.auth.id},
    )

    if team.captain_id == user_id:
        logger.warning('Member removal rejected, target is captain', extra={'team_id': pk})
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Captain cannot be removed from team.')

    assert_can_remove_member(team)

    removed_user = get_object_or_404(User, id=user_id)
    deleted_count, _ = TeamMember.objects.filter(team=team, user_id=user_id).delete()
    if deleted_count == 0:
        logger.warning(
            'Member removal rejected, not a member',
            extra={'team_id': pk, 'target_user_id': user_id},
        )
        raise_api_error(HTTPStatus.NOT_FOUND, 'User is not a team member.')

    member_removed.send(sender=remove_member_from_team, team=team, user=removed_user)

    clear_invitation_states_for_member(team=team, user_id=user_id)
    clear_join_request_states_for_member(team=team, user_id=user_id)
    logger.info(
        'Member removed',
        extra={'team_id': pk, 'target_user_id': user_id, 'user_id': request.auth.id},
    )
    return 204, None


@router.post(
    '/{int:pk}/leave',
    operation_id='leaveTeam',
    url_name='team_leave',
    response={200: LeaveTeamResponse, 400: ErrorResponse, 401: ErrorResponse, 404: ErrorResponse},
)
def leave_team(request, pk: int):
    team = get_object_or_404(get_team_queryset(), pk=pk)
    logger.info('Leave requested', extra={'team_id': pk, 'user_id': request.auth.id})

    if team.captain_id == request.auth.id:
        logger.warning(
            'Leave rejected, user is captain',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Captain cannot leave the team. Transfer captain role or delete the team.')

    assert_can_remove_member(team)

    deleted_count, _ = TeamMember.objects.filter(team=team, user=request.auth).delete()
    if deleted_count == 0:
        logger.warning(
            'Leave rejected, not a member',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.BAD_REQUEST, 'You are not a team member of this team.')

    member_left.send(sender=leave_team, team=team, user=request.auth)

    clear_invitation_states_for_member(team=team, user=request.auth)
    clear_join_request_states_for_member(team=team, user=request.auth)
    logger.info('User left team', extra={'team_id': pk, 'user_id': request.auth.id})
    return {'detail': 'You left the team.'}


# --------------------------------------------------------------------------
# Invitations (inbox)
# --------------------------------------------------------------------------

@router.get(
    '/invitations',
    operation_id='listTeamInvitations',
    url_name='team_invitations',
    response={200: list[TeamInvitationInboxResponse], 401: ErrorResponse},
)
@paginate(APIPageNumberPagination)
def list_team_invitations(request):
    logger.debug('Listing invitation inbox', extra={'user_id': request.auth.id})
    queryset = (
        TeamInvitation.objects.select_related('team', 'team__captain', 'invited_by')
        .annotate(team_member_count=Count('team__members', distinct=True))
        .filter(user=request.auth)
        .exclude(team__team_members__user=request.auth)
        .order_by('-created_at')
    )
    invitations = list(queryset)
    return [
        {
            'id': invitation.id,
            'team': {
                'id': invitation.team_id,
                'name': invitation.team.name,
                'is_public': invitation.team.is_public,
                'captain_id': invitation.team.captain_id,
                'captain_name': invitation.team.captain.full_name or invitation.team.captain.username,
                'members_count': invitation.team_member_count,
            },
            'status': invitation.status,
            'created_at': invitation.created_at,
            'responded_at': invitation.responded_at,
            'invited_by': _member_response_data(invitation.invited_by, request)
            if invitation.invited_by_id else None,
        }
        for invitation in invitations
    ]


def mark_invitation_notification_read(*, user, team_id):
    notifications = Notification.objects.filter(
        recipient=user,
        event_type='team_invitation_received',
        is_read=False,
        message__contains=f'[team:{team_id}:',
    )
    notification_ids = list(notifications.values_list('id', flat=True))
    if not notification_ids:
        return

    notifications.update(is_read=True)
    emit_read_status_changed(user.id, notification_ids, True)
    unread_count = Notification.objects.filter(recipient=user, is_read=False).count()
    emit_unread_count_updated(user.id, unread_count)


def respond_to_invitation(request, invitation_id: int, new_status: str):
    logger.info(
        'Responding to invitation',
        extra={
            'invitation_id': invitation_id,
            'user_id': request.auth.id,
            'new_status': new_status,
        },
    )

    with transaction.atomic():
        invitation = get_object_or_404(
            TeamInvitation.objects.select_for_update(of=('self',)).select_related('team__captain'),
            id=invitation_id,
            user=request.auth,
        )

        if invitation.status != TeamInvitation.STATUS_INVITED:
            logger.warning(
                'Invitation response rejected, already processed',
                extra={'invitation_id': invitation_id, 'status': invitation.status},
            )
            raise_api_error(HTTPStatus.BAD_REQUEST, 'This invitation is already processed.')

        now = timezone.now()

        if new_status == TeamInvitation.STATUS_ACCEPTED:
            assert_team_not_in_active_tournament(invitation.team)
            TeamMember.objects.get_or_create(team=invitation.team, user=request.auth)
            pending_requests = TeamJoinRequest.objects.filter(
                team=invitation.team,
                user=request.auth,
                status=TeamJoinRequest.STATUS_PENDING,
            )
            for join_request in pending_requests:
                join_request.status = TeamJoinRequest.STATUS_DECLINED
                join_request.reviewed_by = invitation.team.captain
                join_request.reviewed_at = now
                join_request.save(update_fields=['status', 'reviewed_by', 'reviewed_at', 'updated_at'])
            # Drop any stale duplicates but keep this one so it stays persisted
            # with its accepted status (signal receivers get a saved instance).
            TeamInvitation.objects.filter(
                team=invitation.team, user=request.auth,
            ).exclude(pk=invitation.pk).delete()

        invitation.status = new_status
        invitation.responded_at = now
        invitation.save(update_fields=['status', 'responded_at', 'updated_at'])


    mark_invitation_notification_read(user=request.auth, team_id=invitation.team_id)

    invitation_responded.send(sender=respond_to_invitation, invitation=invitation)

    logger.info(
        'Invitation responded',
        extra={
            'status': new_status,
            'invitation_id': invitation_id,
            'team_id': invitation.team_id,
            'user_id': request.auth.id,
        },
    )

    team = get_object_or_404(get_team_queryset(), pk=invitation.team_id)
    return _team_response_data(team, request)


@router.post(
    '/invitations/{int:invitation_id}/accept',
    operation_id='acceptTeamInvitation',
    url_name='team_invitation_accept',
    response={200: AcceptTeamInvitationResponse, 400: ErrorResponse, 401: ErrorResponse, 404: ErrorResponse},
)
def accept_team_invitation(request, invitation_id: int):
    return respond_to_invitation(request, invitation_id, TeamInvitation.STATUS_ACCEPTED)


@router.post(
    '/invitations/{int:invitation_id}/decline',
    operation_id='declineTeamInvitation',
    url_name='team_invitation_decline',
    response={200: DeclineTeamInvitationResponse, 400: ErrorResponse, 401: ErrorResponse, 404: ErrorResponse},
)
def decline_team_invitation(request, invitation_id: int):
    return respond_to_invitation(request, invitation_id, TeamInvitation.STATUS_DECLINED)


# --------------------------------------------------------------------------
# Join requests
# --------------------------------------------------------------------------

@router.post(
    '/{int:pk}/join-requests',
    operation_id='createTeamJoinRequest',
    url_name='team_join_request_create',
    response={200: CreateTeamJoinRequestResponse, 400: ErrorResponse, 401: ErrorResponse, 404: ErrorResponse},
)
def create_team_join_request(request, pk: int):
    team = get_object_or_404(get_team_queryset(), pk=pk)
    logger.info('Join request requested', extra={'team_id': pk, 'user_id': request.auth.id})
    assert_team_not_in_active_tournament(team)

    if not team.is_public:
        logger.warning(
            'Join request rejected, private team',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.BAD_REQUEST, 'Join requests are available only for public teams.')

    if is_team_member(team, request.auth):
        logger.warning(
            'Join request rejected, already a member',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.BAD_REQUEST, 'You are already in this team.')

    if TeamInvitation.objects.filter(
        team=team,
        user=request.auth,
        status=TeamInvitation.STATUS_INVITED,
    ).exists():
        logger.warning(
            'Join request rejected, pending invitation exists',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.BAD_REQUEST, 'You already have an invitation to this team.')

    if TeamJoinRequest.objects.filter(
        team=team,
        user=request.auth,
        status=TeamJoinRequest.STATUS_PENDING,
    ).exists():
        logger.warning(
            'Join request rejected, already pending',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.BAD_REQUEST, 'You already have a pending join request for this team.')

    join_request = TeamJoinRequest.objects.create(
        team=team,
        user=request.auth,
        status=TeamJoinRequest.STATUS_PENDING,
    )
    logger.info(
        'Join request created',
        extra={
            'join_request_id': join_request.id,
            'team_id': pk,
            'user_id': request.auth.id,
        },
    )

    join_request_received.send(sender=create_team_join_request, join_request=join_request)

    return 200, {'detail': 'Join request sent.'}


def review_join_request(request, pk: int, request_id: int, new_status: str):
    team = get_object_or_404(get_team_queryset(), pk=pk)
    if team.captain_id != request.auth.id:
        logger.warning(
            'Join request review rejected, not captain',
            extra={'team_id': pk, 'join_request_id': request_id, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.FORBIDDEN, 'Only captain can review join requests.')

    logger.info(
        'Reviewing join request',
        extra={
            'team_id': pk,
            'join_request_id': request_id,
            'new_status': new_status,
            'user_id': request.auth.id,
        },
    )

    with transaction.atomic():
        join_request = get_object_or_404(
            TeamJoinRequest.objects.select_for_update(of=('self',)).select_related('user'),
            id=request_id,
            team=team,
        )
        if join_request.status != TeamJoinRequest.STATUS_PENDING:
            logger.warning(
                'Join request review rejected, already processed',
                extra={'join_request_id': request_id, 'status': join_request.status},
            )
            raise_api_error(HTTPStatus.BAD_REQUEST, 'This join request is already processed.')

        if new_status == TeamJoinRequest.STATUS_ACCEPTED:
            assert_team_not_in_active_tournament(team)

        join_request.status = new_status
        join_request.reviewed_by = request.auth
        join_request.reviewed_at = timezone.now()
        join_request.save(update_fields=['status', 'reviewed_by', 'reviewed_at', 'updated_at'])

        if new_status == TeamJoinRequest.STATUS_ACCEPTED:
            TeamMember.objects.get_or_create(team=team, user=join_request.user)
            clear_invitation_states_for_member(team=team, user=join_request.user)

    logger.info(
        'Join request reviewed',
        extra={
            'status': new_status,
            'join_request_id': request_id,
            'team_id': pk,
            'applicant_id': join_request.user_id,
            'user_id': request.auth.id,
        },
    )

    join_request_responded.send(sender=review_join_request, join_request=join_request)

    team = get_object_or_404(get_team_queryset(), pk=pk)
    return _team_response_data(team, request)


@router.post(
    '/{int:pk}/join-requests/{int:request_id}/accept',
    operation_id='acceptTeamJoinRequest',
    url_name='team_join_request_accept',
    response={200: AcceptTeamJoinRequestResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
def accept_team_join_request(request, pk: int, request_id: int):
    return review_join_request(request, pk, request_id, TeamJoinRequest.STATUS_ACCEPTED)


@router.post(
    '/{int:pk}/join-requests/{int:request_id}/decline',
    operation_id='declineTeamJoinRequest',
    url_name='team_join_request_decline',
    response={200: DeclineTeamJoinRequestResponse, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
def decline_team_join_request(request, pk: int, request_id: int):
    return review_join_request(request, pk, request_id, TeamJoinRequest.STATUS_DECLINED)


# --------------------------------------------------------------------------
# Per-team lists (captain / admin)
# --------------------------------------------------------------------------

@router.get(
    '/{int:pk}/invitations',
    operation_id='listTeamInvitationsByTeam',
    url_name='team_invitations_by_team',
    response={200: list[TeamInvitationResponse], 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
@paginate(APIPageNumberPagination)
def list_team_invitations_by_team(request, pk: int):
    team = get_object_or_404(get_team_queryset(), pk=pk)
    if team.captain_id != request.auth.id and not is_platform_admin(request.auth):
        logger.warning(
            'Invitation list rejected',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.FORBIDDEN, 'Only captain or admin can view team invitations.')

    logger.debug(
        'Listing team invitations',
        extra={'team_id': pk, 'user_id': request.auth.id},
    )
    member_ids = {member.id for member in team.members.all()}
    member_ids.add(team.captain_id)

    queryset = (
        TeamInvitation.objects.filter(team=team)
        .exclude(user_id__in=member_ids)
        .select_related('user', 'invited_by')
        .order_by('-created_at')
    )
    invitations = list(queryset)
    return [
        {
            'id': invitation.id,
            'user': _member_response_data(invitation.user, request),
            'status': invitation.status,
            'created_at': invitation.created_at,
            'responded_at': invitation.responded_at,
            'invited_by_id': invitation.invited_by_id,
        }
        for invitation in invitations
    ]


@router.delete(
    '/{int:pk}/invitations/{int:invitation_id}',
    operation_id='revokeTeamInvitation',
    url_name='team_invitation_revoke',
    response={204: None, 400: ErrorResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
def revoke_team_invitation(request, pk: int, invitation_id: int):
    with transaction.atomic():
        team = get_object_or_404(Team.objects.select_for_update(), pk=pk)
        if team.captain_id != request.auth.id:
            raise_api_error(HTTPStatus.FORBIDDEN, 'Only the team captain can revoke invitations.')

        invitation = get_object_or_404(
            TeamInvitation.objects.select_for_update().select_related('user'),
            pk=invitation_id,
            team=team,
            status=TeamInvitation.STATUS_INVITED,
        )
        invited_user = invitation.user
        invitation.delete()

    mark_invitation_notification_read(user=invited_user, team_id=team.id)
    logger.info(
        'Team invitation revoked',
        extra={'team_id': pk, 'invitation_id': invitation_id, 'user_id': request.auth.id},
    )
    return 204, None


@router.get(
    '/{int:pk}/join-requests',
    operation_id='listTeamJoinRequestsByTeam',
    url_name='team_join_request_list',
    response={200: list[TeamJoinRequestResponse], 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse},
)
@paginate(APIPageNumberPagination)
def list_team_join_requests_by_team(request, pk: int):
    team = get_object_or_404(get_team_queryset(), pk=pk)
    if team.captain_id != request.auth.id and not is_platform_admin(request.auth):
        logger.warning(
            'Join request list rejected',
            extra={'team_id': pk, 'user_id': request.auth.id},
        )
        raise_api_error(HTTPStatus.FORBIDDEN, 'Only captain or admin can view team join requests.')

    logger.debug(
        'Listing team join requests',
        extra={'team_id': pk, 'user_id': request.auth.id},
    )
    queryset = (
        TeamJoinRequest.objects.filter(team=team)
        .select_related('user', 'reviewed_by')
        .order_by('-created_at')
    )
    join_requests = list(queryset)
    return [
        {
            'id': join_request.id,
            'user': _member_response_data(join_request.user, request),
            'status': join_request.status,
            'created_at': join_request.created_at,
            'reviewed_at': join_request.reviewed_at,
            'reviewed_by_id': join_request.reviewed_by_id,
        }
        for join_request in join_requests
    ]
