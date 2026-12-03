import { describe, expect, it } from 'vitest'
import {
  createTournamentFormDefaults,
  toTournamentUpdatePayload,
} from './useTournamentForm'

describe('toTournamentUpdatePayload', () => {
  it('leaves unlimited capacity unchanged when editing another field', () => {
    const original = {
      ...createTournamentFormDefaults(),
      max_teams: null,
      min_team_members: null,
    }
    const values = {
      ...original,
      description: 'Updated tournament description',
    }

    expect(toTournamentUpdatePayload(values, original)).toEqual({
      description: 'Updated tournament description',
    })
  })

  it('sends null when a numeric capacity limit is cleared', () => {
    const original = { ...createTournamentFormDefaults(), max_teams: 8 }
    const values = { ...original, max_teams: null }

    expect(toTournamentUpdatePayload(values, original)).toEqual({ max_teams: null })
  })
})
