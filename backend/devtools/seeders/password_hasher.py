"""Cheap password hashing used only for development seed accounts."""

from django.contrib.auth.hashers import PBKDF2PasswordHasher


class SeedPasswordHasher(PBKDF2PasswordHasher):
    """A deliberately cheap hasher for accounts sharing a public test password."""

    algorithm = 'pbkdf2_sha256'
    iterations = 10_000
