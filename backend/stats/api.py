import logging
from datetime import timedelta

from django.db.models import Avg, Count, Q
from django.db.models.functions import TruncDate
from django.shortcuts import get_object_or_404
from django.utils import timezone
from ninja import Router

from accounts.models import User
from backend.auth import JWTAuth
from backend.permissions import is_platform_admin
from evaluation.models import LeaderboardEntry, SubmissionEvaluation
from teams.models import Team
from tournaments.models import Submission, Tournament, TournamentTeamRegistration

from backend.schemas import ErrorResponse
from backend.errors import raise_api_error
from http import HTTPStatus
from .schemas import AdminStatsResponse, PlayerStatsResponse, TeamStatsResponse, TournamentStatsResponse

logger = logging.getLogger(__name__)

router = Router(tags=['stats'], auth=JWTAuth())


def _round2(value):
    return round(float(value), 2) if value is not None else 0.0


def _win_rate(wins, total):
    return round(wins / total * 100, 2) if total else 0.0


def _team_results(team):
    entries = LeaderboardEntry.objects.filter(
        team=team,
        round__isnull=True,
        tournament__status=Tournament.STATUS_FINISHED,
    )
    total = entries.values('tournament_id').distinct().count()
    wins = entries.filter(rank=1).values('tournament_id').distinct().count()

    return total, wins, max(total - wins, 0)


@router.get('/player', operation_id='getPlayerStats', url_name='stats-player', response={200: PlayerStatsResponse, 401: ErrorResponse})
def get_player_stats(request):
    logger.debug('Fetching player stats', extra={
        'user_id': request.auth.id
    })
    teams = Team.objects.filter(Q(captain=request.auth) | Q(team_members__user=request.auth)).distinct()
    team = teams.order_by('id').first()

    tournament_ids = TournamentTeamRegistration.objects.filter(
        team__in=teams,
        tournament__status=Tournament.STATUS_FINISHED,
    ).values_list('tournament_id', flat=True).distinct()
    total = tournament_ids.count()

    wins = LeaderboardEntry.objects.filter(
        round__isnull=True,
        rank=1,
        team__in=teams,
        tournament__status=Tournament.STATUS_FINISHED,
        tournament_id__in=tournament_ids,
    ).values('tournament_id').distinct().count()
    evaluation_query = SubmissionEvaluation.objects.filter(
        assignment__submission__team__in=teams,
    ).exclude(scores=[])
    evaluation_summary = evaluation_query.aggregate(
        value=Avg('final_score'),
        count=Count('id'),
    )
    evaluation_history = list(
        evaluation_query.order_by('-created_at', '-id').values(
            'id', 'created_at', 'final_score'
        )[:12]
    )
    evaluation_history.reverse()

    if team is None:
        logger.debug('Player has no teams', extra={
            'user_id': request.auth.id
        })

    return {
            'total_tournaments': total,
            'wins': wins,
            'losses': max(total - wins, 0),
            'win_rate': _win_rate(wins, total),
            'average_evaluation_score': _round2(evaluation_summary['value']),
            'evaluation_count': evaluation_summary['count'],
            'evaluation_history': [
                {
                    'id': evaluation['id'],
                    'evaluated_at': evaluation['created_at'],
                    'score': _round2(evaluation['final_score']),
                }
                for evaluation in evaluation_history
            ],
            'current_team_name': team.name if team else None,
    }


@router.get('/team/{team_id}', operation_id='getTeamStats', url_name='stats-team', response={200: TeamStatsResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse})
def get_team_stats(request, team_id: int):
    logger.debug('Fetching team stats', extra={
        'team_id': team_id,
        'user_id': request.auth.id
    })
    team = get_object_or_404(Team.objects.prefetch_related('members'), pk=team_id)

    if request.auth.id != team.captain_id and not team.members.filter(id=request.auth.id).exists() and not is_platform_admin(request.auth):
        logger.warning('Team stats access denied', extra={
            'team_id': team_id,
            'user_id': request.auth.id
        })
        raise_api_error(HTTPStatus.FORBIDDEN, 'Only team members or admins can view team stats.')

    total, wins, losses = _team_results(team)
    members = list(team.members.all())
    top_player = None
    scores = []

    if members:
        # One grouped query instead of one AVG per member.
        score_rows = (
            SubmissionEvaluation.objects.filter(
                assignment__submission__team=team,
                assignment__submission__created_by__in=members,
            ).exclude(scores=[])
            .values('assignment__submission__created_by')
            .annotate(value=Avg('final_score'), evaluation_count=Count('id'))
        )
        scores_by_player = {
            row['assignment__submission__created_by']: row['value']
            for row in score_rows
        }
        evaluation_counts_by_player = {
            row['assignment__submission__created_by']: row['evaluation_count']
            for row in score_rows
        }
        scores = [
            {
                'id': player.id,
                'username': player.username,
                'average_evaluation_score': _round2(scores_by_player.get(player.id)),
                'evaluation_count': evaluation_counts_by_player[player.id],
            }
            for player in members
            if player.id in scores_by_player
        ]
        if scores:
            top_score = max(
                scores,
                key=lambda item: (item['average_evaluation_score'], -item['id']),
            )
            top_player = {
                'id': top_score['id'],
                'username': top_score['username'],
                'average_evaluation_score': top_score['average_evaluation_score'],
            }
    else:
        logger.debug('Team has no members', extra={
        'team_id': team_id,
     })

    average = SubmissionEvaluation.objects.filter(
        assignment__submission__team=team,
    ).exclude(scores=[]).aggregate(value=Avg('final_score'))['value']

    return {
            'team_id': team.id,
            'team_name': team.name,
            'total_tournaments': total,
            'wins': wins,
            'losses': losses,
            'win_rate': _win_rate(wins, total),
            'average_member_evaluation_score': _round2(average),
            'active_members_count': len(members),
            'evaluated_members': scores,
            'top_player': top_player,
    }


@router.get('/tournament/{tournament_id}', operation_id='getTournamentStats', url_name='stats-tournament', response={200: TournamentStatsResponse, 401: ErrorResponse, 403: ErrorResponse, 404: ErrorResponse})
def get_tournament_stats(request, tournament_id: int):
    logger.debug('Fetching tournament stats', extra={
        'tournament_id': tournament_id,
        'user_id': request.auth.id
    })
    tournament = get_object_or_404(Tournament, pk=tournament_id)

    if not (is_platform_admin(request.auth) or tournament.created_by_id == request.auth.id):
        logger.warning('Tournament stats access denied', extra={
            'tournament_id': tournament_id,
            'user_id': request.auth.id
        })
        raise_api_error(403, 'Only organizer or admin can view tournament stats.')

    registrations = TournamentTeamRegistration.objects.filter(tournament=tournament, is_active=True)
    team_ids = list(registrations.values_list('team_id', flat=True))
    total = len(team_ids)
    submissions = Submission.objects.filter(round__tournament=tournament)
    average = SubmissionEvaluation.objects.filter(assignment__submission__round__tournament=tournament).aggregate(value=Avg('final_score'))['value']
    top = LeaderboardEntry.objects.filter(tournament=tournament, round__isnull=True).select_related('team').order_by('rank', '-average_score')[:3]

    if not tournament.max_teams:
        logger.debug('Tournament has no max_teams, fill_rate will be 0', extra={
            'tournament_id': tournament_id,
        })

    return {
            'tournament_id': tournament.id,
            'tournament_name': tournament.name,
            'total_registered_teams': total,
            'total_registered_players': User.objects.filter(
                teams__id__in=team_ids
            ).distinct().count(),
            'fill_rate': _win_rate(total, tournament.max_teams or 0),
            'completed_matches': submissions.filter(
                jury_assignments__evaluation__isnull=False
            ).distinct().count(),
            'total_matches': submissions.count(),
            'average_evaluation_score': _round2(average),
            'top_teams': [
                {
                    'team_id': entry.team_id,
                    'team_name': entry.team.name,
                    'rank': entry.rank,
                    'average_score': _round2(entry.average_score),
                }
                for entry in top
            ],
    }

@router.get('/admin', operation_id='getAdminStats', url_name='stats-admin', response={200: AdminStatsResponse, 401: ErrorResponse, 403: ErrorResponse})
def get_admin_stats(request):
    if not is_platform_admin(request.auth):
        logger.warning('Admin stats access denied', extra={
            'user_id': request.auth.id
        })
        raise_api_error(HTTPStatus.FORBIDDEN, 'Admin access required.')

    logger.info('Admin stats requested', extra={
        'user_id': request.auth.id
    })
    now = timezone.now()
    today = timezone.localdate(now)
    first_day = today - timedelta(days=29)

    # Both registration windows in one query instead of two COUNT(*) round-trips.
    registration_counts = User.objects.aggregate(
        last_7_days=Count('id', filter=Q(date_joined__gte=now - timedelta(days=7))),
        last_30_days=Count('id', filter=Q(date_joined__gte=now - timedelta(days=30))),
    )
    registration_counts_by_day = {
        row['day']: row['count']
        for row in User.objects.filter(
            date_joined__date__range=(first_day, today),
        )
        .annotate(day=TruncDate('date_joined'))
        .values('day')
        .annotate(count=Count('id'))
    }
    registrations_by_day = [
        {
            'date': first_day + timedelta(days=offset),
            'count': registration_counts_by_day.get(first_day + timedelta(days=offset), 0),
        }
        for offset in range(30)
    ]

    return {
            'total_users': User.objects.count(),
            'total_teams': Team.objects.count(),
            'total_tournaments': Tournament.objects.count(),
            'new_registrations_last_7_days': registration_counts['last_7_days'],
            'new_registrations_last_30_days': registration_counts['last_30_days'],
            'active_tournaments': Tournament.objects.filter(
                status__in=[
                    Tournament.STATUS_REGISTRATION,
                    Tournament.STATUS_RUNNING,
                ]
            ).count(),
            'users_by_role': list(
                User.objects.values('role')
                .annotate(count=Count('id'))
                .order_by('role')
            ),
            'total_evaluation_records': SubmissionEvaluation.objects.count(),
            'registrations_by_day': registrations_by_day,
    }
