import { describe, expect, it } from 'vitest'
import {
  createTournamentFormDefaults,
  toTournamentUpdatePayload,
} from './useTournamentForm'

describe('toTournamentUpdatePayload', () => {
  it('leaves unlimited capacity unchanged when editing another field', () => {
    const original = {
      ...createTournamentFormDefaults(),
      max_teams_no_limit: true,
      min_team_members_no_limit: true,
    }
    const values = {
      ...original,
      description: 'Updated tournament description',
    }

    expect(toTournamentUpdatePayload(values, original)).toEqual({
      description: 'Updated tournament description',
    })
  })

  it('sends null when no limit is selected without changing the count', () => {
    const original = {
      ...createTournamentFormDefaults(),
      max_teams: 8,
      max_teams_no_limit: false,
    }
    const values = { ...original, max_teams_no_limit: true }

    expect(toTournamentUpdatePayload(values, original)).toEqual({ max_teams: null })
    expect(values.max_teams).toBe(8)
  })
})
