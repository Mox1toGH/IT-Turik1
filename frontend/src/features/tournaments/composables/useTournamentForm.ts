import type { Ref } from 'vue'
import type { FormErrors } from '@/composables/useForm'
import { combineDateAndTime } from '@/lib/date'

export interface TournamentFormFields {
  name: string
  description: string
  startDate: Date | null
  startTime: string
  endDate: Date | null
  endTime: string
  max_teams: number
  max_teams_no_limit: boolean
  min_team_members: number
  min_team_members_no_limit: boolean
}

export interface TournamentFormController {
  fields: Ref<TournamentFormFields>
  errors: Ref<FormErrors>
  validateField: (field: string) => void
}

export interface TournamentFormPayload {
  name: string
  description: string
  max_teams: number | null
  min_team_members: number | null
  start_date: string
  end_date: string
}

export function createTournamentFormDefaults(): TournamentFormFields {
  const startDateTime = new Date()
  startDateTime.setHours(startDateTime.getHours() + 1, 0, 0, 0)

  const endDateTime = new Date(startDateTime)
  endDateTime.setDate(endDateTime.getDate() + 1)

  return {
    name: '',
    description: '',
    startDate: startDateTime,
    startTime: toTime(startDateTime),
    endDate: endDateTime,
    endTime: toTime(endDateTime),
    max_teams: 2,
    max_teams_no_limit: true,
    min_team_members: 2,
    min_team_members_no_limit: true,
  }
}

export function toTournamentPayload(values: TournamentFormFields): TournamentFormPayload {
  if (!values.startDate || !values.endDate) {
    throw new Error('Start and end dates are required.')
  }
  return {
    name: values.name,
    description: values.description,
    max_teams: values.max_teams_no_limit ? null : values.max_teams,
    min_team_members: values.min_team_members_no_limit ? null : values.min_team_members,
    start_date: combineDateAndTime(values.startDate, values.startTime).toISOString(),
    end_date: combineDateAndTime(values.endDate, values.endTime).toISOString(),
  }
}

export function toTournamentUpdatePayload(
  values: TournamentFormFields,
  original: TournamentFormFields,
): Partial<TournamentFormPayload> {
  if (!values.startDate || !values.endDate) {
    throw new Error('Start and end dates are required.')
  }

  const payload: Partial<TournamentFormPayload> = {}

  if (values.name !== original.name) payload.name = values.name
  if (values.description !== original.description) payload.description = values.description
  const maxTeams = values.max_teams_no_limit ? null : values.max_teams
  const originalMaxTeams = original.max_teams_no_limit ? null : original.max_teams
  if (maxTeams !== originalMaxTeams) payload.max_teams = maxTeams

  const minTeamMembers = values.min_team_members_no_limit ? null : values.min_team_members
  const originalMinTeamMembers = original.min_team_members_no_limit
    ? null
    : original.min_team_members
  if (minTeamMembers !== originalMinTeamMembers) payload.min_team_members = minTeamMembers

  if (
    values.startDate.getTime() !== original.startDate?.getTime() ||
    values.startTime !== original.startTime
  ) {
    payload.start_date = combineDateAndTime(values.startDate, values.startTime).toISOString()
  }

  if (
    values.endDate.getTime() !== original.endDate?.getTime() ||
    values.endTime !== original.endTime
  ) {
    payload.end_date = combineDateAndTime(values.endDate, values.endTime).toISOString()
  }

  return payload
}

export function toTime(value: Date | string): string {
  const date = new Date(value)
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  return `${hours}:${minutes}`
}
