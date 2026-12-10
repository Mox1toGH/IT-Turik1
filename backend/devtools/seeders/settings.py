"""Shared settings and catalogs used by development seeders and generators."""

from dataclasses import dataclass


SEED_EMAIL_DOMAIN = '@seed.local'
SEED_NAME_PREFIX = 'seed_'
SEED_PASSWORD = 'Test1234$'
SEED_MARK = ' — '

DEFAULT_SEED = 20240517
SIZES = ('small', 'medium', 'large')
DEFAULT_SIZE = 'medium'


@dataclass(frozen=True)
class SizeProfile:
    """Bulk volume per size; scenario entities stay identical at every size."""

    extra_users: int
    extra_teams: int
    extra_tournaments: int

    @property
    def describe(self) -> str:
        return (
            f'+{self.extra_users} users, +{self.extra_teams} teams, '
            f'+{self.extra_tournaments} tournaments'
        )


SIZE_PROFILES: dict[str, SizeProfile] = {
    'small': SizeProfile(extra_users=8, extra_teams=2, extra_tournaments=0),
    'medium': SizeProfile(extra_users=30, extra_teams=10, extra_tournaments=4),
    'large': SizeProfile(extra_users=120, extra_teams=45, extra_tournaments=15),
}

FIRST_NAMES = (
    'Anna', 'Bohdan', 'Cyril', 'Daria', 'Eduard', 'Flora', 'Hryhoriy', 'Iryna',
    'Kostiantyn', 'Liubov', 'Maksym', 'Nataliia', 'Oleksandr', 'Polina', 'Roman',
    'Sofia', 'Taras', 'Valeriia', 'Yaroslav', 'Zoriana',
)
LAST_NAMES = (
    'Bondar', 'Chernenko', 'Datsenko', 'Fedorova', 'Hrytsenko', 'Ivanova',
    'Kravets', 'Lytvyn', 'Moroz', 'Nechiporuk', 'Oliynyk', 'Pavlenko',
    'Rusnak', 'Savchenko', 'Tkachuk', 'Us', 'Vasylenko', 'Wirth', 'Yaremchuk', 'Zelinka',
)
CITIES = ('Kyiv', 'Lviv', 'Odesa', 'Kharkiv', 'Dnipro', 'Vinnytsia', 'Ivano-Frankivsk')
SCHOOLS = (
    'Central Lyceum',
    'Riverside Secondary School',
    'Innovation Gymnasium',
    'City Science Lyceum',
    'Community School No. 12',
)
BENEFIT_OPTIONS = (
    'large_family',
    'low_income_family',
    'single_parent',
    'child_with_disability',
    'fallen_service_member_family',
    'military_combatant_family',
    'foster_family',
    'other',
)
PY_STACK = ('Python 3.12', 'Django 5.2', 'PostgreSQL 16')

DEFAULT_CRITERIA = (
    {'id': 'crit_functionality', 'name': 'Functionality', 'description': 'Does the submission do what the brief asks?', 'max_score': 40},
    {'id': 'crit_code_quality', 'name': 'Code Quality', 'description': 'Readability, typing, and test coverage.', 'max_score': 30},
    {'id': 'crit_design', 'name': 'Design', 'description': 'Architecture and adherence to the brief.', 'max_score': 30},
)
