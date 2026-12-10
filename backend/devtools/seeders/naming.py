"""Naming and identification helpers shared by seed scenarios and reset."""

from .settings import SEED_EMAIL_DOMAIN, SEED_MARK, SEED_NAME_PREFIX


def scenario_name(subject: str, scenario: str) -> str:
    return f'{subject}{SEED_MARK}{scenario}'


def seed_email(slug: str) -> str:
    return f'{slug}{SEED_EMAIL_DOMAIN}'


def bulk_name(subject: str, index: int) -> str:
    return f'{SEED_NAME_PREFIX}{subject} Bulk {index:03d}'


def bulk_email(slug: str, index: int) -> str:
    return f'{SEED_NAME_PREFIX}{slug}.{index:03d}{SEED_EMAIL_DOMAIN}'


def is_seeded_name(value: str) -> bool:
    return SEED_MARK in value or value.startswith(SEED_NAME_PREFIX)


def is_seeded_email(value: str) -> bool:
    return value.endswith(SEED_EMAIL_DOMAIN)
