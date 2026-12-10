"""Datetime helpers used by seed scenarios."""

from datetime import timedelta

from django.utils import timezone


def hours(count: int) -> timedelta:
    return timedelta(hours=count)


def days(count: int) -> timedelta:
    return timedelta(days=count)


def now():
    return timezone.now()
