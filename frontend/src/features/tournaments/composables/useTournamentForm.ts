import type { Ref } from 'vue'
import type { FormErrors } from '@/composables/useForm'
import { combineDateAndTime } from '@/lib/date'

export interface TournamentFormFields {
  name: string
  description: string
  startDate: Date
  startTime: string
  endDate: Date
  endTime: string
  max_teams: number | null
  min_team_members: number | null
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
    max_teams: null,
    min_team_members: null,
  }
}

export function toTournamentPayload(values: TournamentFormFields): TournamentFormPayload {
  return {
    name: values.name,
    description: values.description,
    max_teams: values.max_teams,
    min_team_members: values.min_team_members,
    start_date: combineDateAndTime(values.startDate, values.startTime).toISOString(),
    end_date: combineDateAndTime(values.endDate, values.endTime).toISOString(),
  }
}

export function toTournamentUpdatePayload(
  values: TournamentFormFields,
  original: TournamentFormFields,
): Partial<TournamentFormPayload> {
  const payload: Partial<TournamentFormPayload> = {}

  if (values.name !== original.name) payload.name = values.name
  if (values.description !== original.description) payload.description = values.description
  if (values.max_teams !== original.max_teams) payload.max_teams = values.max_teams
  if (values.min_team_members !== original.min_team_members)
    payload.min_team_members = values.min_team_members

  if (
    values.startDate.getTime() !== original.startDate.getTime() ||
    values.startTime !== original.startTime
  ) {
    payload.start_date = combineDateAndTime(values.startDate, values.startTime).toISOString()
  }

  if (
    values.endDate.getTime() !== original.endDate.getTime() ||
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
