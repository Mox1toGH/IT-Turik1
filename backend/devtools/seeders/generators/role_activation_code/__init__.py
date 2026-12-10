"""Factory for seeded role activation codes."""

from django.utils import timezone

from accounts.models import RoleActivationCode


def make_role_activation_code(*, code: str, role: str, created_by, is_used: bool = False, used_by=None):
    obj, _ = RoleActivationCode.objects.get_or_create(
        code=code,
        defaults={'role': role, 'created_by': created_by},
    )
    if obj.is_used != is_used or obj.used_by_id != getattr(used_by, 'id', None):
        obj.is_used = is_used
        obj.used_by = used_by
        obj.used_at = timezone.now() if is_used else None
        obj.save()
    return obj
