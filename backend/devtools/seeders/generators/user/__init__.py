"""Factory for seeded user accounts."""

from django.contrib.auth import get_user_model

from ...rng import Rng
from ...settings import SEED_PASSWORD
from ..registry import generate_fields

User = get_user_model()


def make_user(
    *,
    rng: Rng,
    username: str,
    email: str,
    full_name: str,
    role: str = 'team',
    password: str = SEED_PASSWORD,
    needs_onboarding: bool = False,
    city: str | None = None,
    is_staff: bool = False,
    is_superuser: bool = False,
):
    """Create or refresh a user, composing field modules under core scenario data."""
    values = generate_fields(
        User,
        rng,
        context={'role': role, 'needs_onboarding': needs_onboarding},
        disabled=rng.disabled_generators,
    )
    if city is not None:
        values['city'] = city
    values.update({
        'email': email,
        'full_name': full_name,
        'role': role,
        'needs_onboarding': needs_onboarding,
        'is_staff': is_staff,
        'is_superuser': is_superuser,
        'is_active': True,
    })

    user, created = User.objects.get_or_create(username=username, defaults=values)
    changed_fields = []
    for field, value in values.items():
        if getattr(user, field) != value:
            setattr(user, field, value)
            changed_fields.append(field)

    if created or not user.password:
        user.set_password(password)
        changed_fields.append('password')

    if changed_fields:
        user.save(update_fields=sorted(set(changed_fields)))
    return user
