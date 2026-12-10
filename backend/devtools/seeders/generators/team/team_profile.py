"""Organization and age-category fields for seeded teams."""

FIELDS = ('organization', 'age_category')


def generate(rng, context):
    index = rng.randint(1, 30)
    return {
        'organization': f'Seed Organization {index:02d}',
        'age_category': rng.pick(('younger', 'older')),
    }
