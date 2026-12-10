"""Factory for seeded tournament rounds."""

from tournaments.models import Round

from ...settings import DEFAULT_CRITERIA


def make_round(
    *,
    tournament,
    name: str,
    start_date,
    end_date,
    status: str,
    description: dict,
    tech_requirements: dict,
    must_have_requirements: dict,
    criteria=None,
    materials=None,
    passing_count=None,
    evaluation_criteria: str = Round.EVALUATION_SCORE,
):
    round_obj = Round.objects.filter(tournament=tournament, name=name).first()
    if round_obj is None:
        round_obj = Round(tournament=tournament, name=name)

    round_obj.start_date = start_date
    round_obj.end_date = end_date
    round_obj.status = status
    round_obj.description = description
    round_obj.tech_requirements = tech_requirements
    round_obj.must_have_requirements = must_have_requirements
    round_obj.criteria = criteria if criteria is not None else list(DEFAULT_CRITERIA)
    round_obj.materials = materials if materials is not None else []
    round_obj.passing_count = passing_count
    round_obj.evaluation_criteria = evaluation_criteria

    siblings = Round.objects.filter(tournament=tournament).exclude(pk=round_obj.pk)
    overlapping = list(
        siblings.filter(start_date__lt=round_obj.end_date, end_date__gt=round_obj.start_date)
        .values_list('name', flat=True)
    )
    active_siblings = list(
        siblings.filter(status=Round.STATUS_ACTIVE).values_list('name', flat=True)
    )

    if round_obj.status == Round.STATUS_ACTIVE and active_siblings:
        raise ValueError(
            f'Cannot seed round "{name}" as active: '
            f'{active_siblings[0]} is already active in this tournament.'
        )

    round_obj.full_clean(exclude=['banner'])
    if overlapping:
        raise ValueError(f'Round "{name}" overlaps {overlapping[0]}')
    round_obj.save()
    return round_obj
