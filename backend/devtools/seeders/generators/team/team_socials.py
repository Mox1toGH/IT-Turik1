"""Social contact fields for seeded teams."""

FIELDS = ('contact_telegram', 'contact_discord')


def generate(rng, context):
    suffix = rng.randint(10_000, 99_999)
    return {
        'contact_telegram': f'seed_team_{suffix}',
        'contact_discord': f'seed_team_{suffix}',
    }
