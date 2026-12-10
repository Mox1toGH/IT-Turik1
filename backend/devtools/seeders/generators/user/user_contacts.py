"""Contact fields for seeded users."""

FIELDS = ('phone', 'contact_discord', 'contact_telegram')


def generate(rng, context):
    if context.get('needs_onboarding'):
        return {'phone': '', 'contact_discord': '', 'contact_telegram': ''}

    suffix = rng.randint(10_000, 99_999)
    return {
        'phone': f'+38050{rng.randint(1000000, 9999999)}',
        'contact_discord': f'seed_user_{suffix}',
        'contact_telegram': f'seed_user_{suffix}',
    }
