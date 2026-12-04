from django.db import transaction
from django.db.models import Q
from backend.ninja_exceptions import ValidationError
from accounts.models import User
from notifications.services import NotificationService
from tournaments.models import Round
from tournaments.models import TournamentTeamRegistration

from .models import JuryAssignment


@transaction.atomic
def replace_round_jury_assignments(round_obj, assignments_data):
    if round_obj.status != Round.STATUS_SUBMISSION_CLOSED:
        raise ValidationError({'status': 'Round must be submission_closed before assignment.'})

    round_submission_ids = set(round_obj.submissions.values_list('id', flat=True))
    payload_submission_ids = []
    jury_count_per_submission = set()
    all_jury_ids = set()

    for item in assignments_data:
        submission_id = item['submission'].id
        jury_ids = item['jury']
        payload_submission_ids.append(submission_id)

        if submission_id not in round_submission_ids:
            raise ValidationError({'submission': f'Submission {submission_id} does not belong to this round.'})

        if len(jury_ids) == 0:
            raise ValidationError({'jury': 'Each submission must have at least one jury member.'})
        if len(jury_ids) != len(set(jury_ids)):
            raise ValidationError({'jury': f'Duplicate jury ids found for submission {submission_id}.'})

        conflicted_jury_ids = set(
            User.objects.filter(pk__in=jury_ids).filter(
                Q(captained_teams__pk=item['submission'].team_id)
                | Q(team_memberships__team_id=item['submission'].team_id)
            ).values_list('id', flat=True)
        )
        if conflicted_jury_ids:
            conflicted_text = ', '.join(str(item) for item in sorted(conflicted_jury_ids))
            raise ValidationError({
                'jury': f'Team members cannot be assigned to evaluate their own submission: {conflicted_text}.'
            })

        jury_count_per_submission.add(len(jury_ids))
        all_jury_ids.update(jury_ids)

    if len(payload_submission_ids) != len(set(payload_submission_ids)):
        raise ValidationError({'submission': 'Duplicate submission entries are not allowed.'})

    missing_submissions = round_submission_ids - set(payload_submission_ids)
    if missing_submissions:
        missing_text = ', '.join(str(item) for item in sorted(missing_submissions))
        raise ValidationError({'submission': f'Assignments are required for all round submissions. Missing: {missing_text}'})

    if len(jury_count_per_submission) != 1:
        raise ValidationError({'jury': 'Each submission must have the same number of jury members.'})

    jury_users = list(User.objects.filter(id__in=all_jury_ids, role='jury'))
    jury_users_by_id = {jury.id: jury for jury in jury_users}
    found_jury_ids = set(jury_users_by_id)
    missing_jury_ids = all_jury_ids - found_jury_ids
    if missing_jury_ids:
        missing_text = ', '.join(str(item) for item in sorted(missing_jury_ids))
        raise ValidationError({'jury': f'Invalid jury user ids or non-jury users: {missing_text}'})

    previous_assignments = set(
        JuryAssignment.objects.filter(submission__round=round_obj).values_list(
            'submission_id',
            'jury_id',
        )
    )
    JuryAssignment.objects.filter(submission__round=round_obj).delete()
    new_assignments = []
    for item in assignments_data:
        submission_id = item['submission'].id
        for jury_id in item['jury']:
            new_assignments.append(JuryAssignment(submission_id=submission_id, jury_id=jury_id))

    if new_assignments:
        JuryAssignment.objects.bulk_create(new_assignments)

    new_assignments = {
        (item['submission'].id, jury_id)
        for item in assignments_data
        for jury_id in item['jury']
    }
    for submission_id, jury_id in sorted(new_assignments - previous_assignments):
        NotificationService.notify(
            recipients=[jury_users_by_id[jury_id]],
            event_type='jury_assignment_received',
            context={
                'round_name': round_obj.name,
                'tournament_name': round_obj.tournament.name,
                '_target': ('submission', submission_id),
            },
        )

    return len(new_assignments)


def get_available_jury(*, round_obj, include_assigned=True):
    jury_queryset = User.objects.filter(role='jury').order_by('id')
    submitting_team_ids = round_obj.submissions.values_list('team_id', flat=True)
    jury_queryset = jury_queryset.exclude(
        Q(captained_teams__submissions__round=round_obj)
        | Q(team_memberships__team_id__in=submitting_team_ids)
    ).distinct()
    if include_assigned:
        return jury_queryset

    assigned_jury_ids = JuryAssignment.objects.filter(
        submission__round=round_obj
    ).values_list('jury_id', flat=True).distinct()
    return jury_queryset.exclude(id__in=assigned_jury_ids)


def apply_passing_count(round_obj) -> dict:
    """
    Apply automatic elimination based on passing_count.
    """
    passing_count = round_obj.passing_count
    if passing_count is None:
        return {
            'applied': False,
            'passing_count': None,
            'total_teams': 0,
            'eliminated_team_ids': [],
            'passed_team_ids': [],
        }

    from evaluation.leaderboard_service import compute_leaderboard

    rankings = compute_leaderboard(round_obj.id)
    total_teams = len(rankings)
    if total_teams == 0:
        return {
            'applied': True,
            'passing_count': passing_count,
            'total_teams': 0,
            'eliminated_team_ids': [],
            'passed_team_ids': [],
        }

    passed_team_ids = [
        row['team_id']
        for row in rankings
        if row['rank'] <= passing_count
    ]
    eliminated_team_ids = [
        row['team_id']
        for row in rankings
        if row['rank'] > passing_count
    ]

    if eliminated_team_ids:
        TournamentTeamRegistration.objects.filter(
            tournament=round_obj.tournament,
            team_id__in=eliminated_team_ids,
            is_active=True,
        ).update(
            is_active=False,
            is_disqualified=False,
            disqualification_reason=f'Eliminated by rank in {round_obj.name}',
        )

    return {
        'applied': True,
        'passing_count': passing_count,
        'total_teams': total_teams,
        'eliminated_team_ids': eliminated_team_ids,
        'passed_team_ids': passed_team_ids,
    }
