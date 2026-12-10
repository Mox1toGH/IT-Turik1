"""Rate limits for account authentication and password endpoints."""

import hashlib
import json

from django.http import HttpRequest
from ninja.throttling import SimpleRateThrottle


class IPRateThrottle(SimpleRateThrottle):
    """Limit requests by client IP, with a distinct bucket per endpoint."""

    scope = ""

    def get_cache_key(self, request: HttpRequest) -> str | None:
        ident = self.get_ident(request)
        if not ident:
            return None
        return self.cache_format % {"scope": self.scope, "ident": ident}


class PayloadIdentityThrottle(SimpleRateThrottle):
    """Limit anonymous requests by a normalized JSON identity field."""

    scope = ""
    identity_field = ""

    def get_cache_key(self, request: HttpRequest) -> str | None:
        client_ip = self.get_ident(request)
        if not client_ip:
            return None

        try:
            payload = json.loads(request.body or b"{}")
        except (UnicodeDecodeError, json.JSONDecodeError):
            payload = {}

        identity = payload.get(self.identity_field, "") if isinstance(payload, dict) else ""
        identity = str(identity).strip().casefold()
        # A separate IP throttle is applied alongside this one, so this bucket
        # also limits distributed attempts against one account/email.
        key_identity = identity or client_ip
        digest = hashlib.sha256(key_identity.encode()).hexdigest()
        return self.cache_format % {"scope": self.scope, "ident": digest}


class LoginIdentityThrottle(PayloadIdentityThrottle):
    scope = "login_identity"
    identity_field = "username"


class PasswordResetIdentityThrottle(PayloadIdentityThrottle):
    scope = "password_reset_identity"
    identity_field = "email"


class ChangePasswordUserThrottle(SimpleRateThrottle):
    scope = "change_password_user"

    def get_cache_key(self, request: HttpRequest) -> str | None:
        user = getattr(request, "auth", None)
        user_id = getattr(user, "pk", None)
        if user_id is None:
            return None
        return self.cache_format % {"scope": self.scope, "ident": user_id}


class PasswordResetConfirmIPThrottle(IPRateThrottle):
    scope = "password_reset_confirm_ip"


class LoginIPThrottle(IPRateThrottle):
    scope = "login_ip"


class RegisterIPThrottle(IPRateThrottle):
    scope = "register_ip"

class UsernameAvailabilityIPThrottle(IPRateThrottle):
    scope = "username_availability_ip"


class PasswordResetIPThrottle(IPRateThrottle):
    scope = "password_reset_ip"


class ChangePasswordIPThrottle(IPRateThrottle):
    scope = "change_password_ip"

