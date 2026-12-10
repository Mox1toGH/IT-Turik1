"""Factory for calendar icons used by seeded events."""

from tournaments.models import Icon


def get_or_create_icon(name: str, path: str) -> Icon:
    icon, _ = Icon.objects.get_or_create(name=name, defaults={'path': path})
    return icon
