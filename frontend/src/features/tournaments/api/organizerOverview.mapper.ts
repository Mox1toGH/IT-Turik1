import type { OrganizerTournamentOverviewResponse } from '@/api/backendAPINinja.schemas'
import type { OrganizerTournamentOverview as OrganizerTournamentOverviewModel } from '../types'

export function mapOrganizerTournamentOverview(
  response: OrganizerTournamentOverviewResponse,
): OrganizerTournamentOverviewModel {
  return {
    total: response.total,
    summary: {
      managed_tournaments: response.summary['managed_tournaments'] ?? 0,
      running: response.summary['running'] ?? 0,
      registration: response.summary['registration'] ?? 0,
      draft: response.summary['draft'] ?? 0,
      finished: response.summary['finished'] ?? 0,
      rounds_waiting_for_evaluation: response.summary['rounds_waiting_for_evaluation'] ?? 0,
    },
    tournaments: response.tournaments.map((tournament) => {
      const nextRoundName: unknown =
        'next_round_name' in tournament ? tournament.next_round_name : undefined

      return {
        id: tournament.id,
        name: tournament.name,
        status: tournament.status,
        registered_teams: tournament.registered_teams,
        active_round_name: tournament.active_round_name ?? null,
        next_round_name: typeof nextRoundName === 'string' ? nextRoundName : null,
        next_deadline: tournament.next_deadline ?? null,
        next_deadline_round: tournament.next_deadline_round ?? null,
        rounds_waiting_for_action: tournament.rounds_waiting_for_action,
      }
    }),
  }
}
