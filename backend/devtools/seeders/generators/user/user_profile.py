"""Profile and education fields for seeded users."""

from ...settings import CITIES, SCHOOLS

FIELDS = ('city', 'school_name', 'school_grade', 'gender')


def generate(rng, context):
    if context.get('needs_onboarding'):
        return {'city': '', 'school_name': '', 'school_grade': '', 'gender': ''}

    return {
        'city': rng.pick(CITIES),
        'school_name': rng.pick(SCHOOLS),
        'school_grade': str(rng.randint(5, 11)),
        'gender': rng.pick(('female', 'male')),
    }
