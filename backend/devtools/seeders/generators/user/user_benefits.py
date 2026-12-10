"""Valid benefits selections and matching free-text details."""

from ...settings import BENEFIT_OPTIONS

FIELDS = ('benefits', 'benefits_other')


def generate(rng, context):
    if context.get('needs_onboarding') or rng.random() < 0.35:
        return {'benefits': ['none'], 'benefits_other': ''}

    benefits = rng.sample(BENEFIT_OPTIONS, rng.randint(1, 2))
    return {
        'benefits': benefits,
        'benefits_other': 'Other eligible family circumstance' if 'other' in benefits else '',
    }
