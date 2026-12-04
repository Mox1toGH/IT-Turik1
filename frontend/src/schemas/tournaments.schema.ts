import { combineDateAndTime } from '@/lib/date'
import { tiptapJsonToText } from '@/lib/utils'
import * as v from 'valibot'

export const TimeSchema = v.pipe(
  v.string(),
  v.regex(/^([01]\d|2[0-3]):[0-5]\d$/, 'Time must be in HH:MM format (00:00–23:59)'),
)

export const CreateTournamentSchema = v.pipe(
  v.object({
    name: v.pipe(v.string(), v.minLength(1, 'Tournament name is required')),
    description: v.pipe(
      v.string(),
      v.minLength(20, 'Description must be at least 20 characters long'),
    ),
    startDate: v.date(),
    startTime: TimeSchema,
    endDate: v.date(),
    endTime: TimeSchema,
    max_teams: v.unknown(),
    max_teams_no_limit: v.boolean(),
    min_team_members: v.unknown(),
    min_team_members_no_limit: v.boolean(),
  }),

  v.forward(
    v.partialCheck(
      [['startDate'], ['endDate'], ['startTime'], ['endTime']],
      (input) => {
        const combinedStartDate = combineDateAndTime(input.startDate, input.startTime)
        const combinedEndDate = combineDateAndTime(input.endDate, input.endTime)

        return combinedEndDate > combinedStartDate
      },
      'End date/time must be after start date/time',
    ),
    ['endDate'],
  ),

  v.forward(
    v.partialCheck(
      [['max_teams'], ['max_teams_no_limit']],
      (input) =>
        input.max_teams_no_limit ||
        (typeof input.max_teams === 'number' &&
          Number.isInteger(input.max_teams) &&
          input.max_teams >= 2),
      'Maximum teams must be at least 2',
    ),
    ['max_teams'],
  ),

  v.forward(
    v.partialCheck(
      [['min_team_members'], ['min_team_members_no_limit']],
      (input) =>
        input.min_team_members_no_limit ||
        (typeof input.min_team_members === 'number' &&
          Number.isInteger(input.min_team_members) &&
          input.min_team_members >= 2),
      'Minimum team members must be at least 2',
    ),
    ['min_team_members'],
  ),

  v.forward(
    v.partialCheck(
      [['max_teams'], ['min_team_members'], ['max_teams_no_limit'], ['min_team_members_no_limit']],
      (input) =>
        input.max_teams_no_limit ||
        input.min_team_members_no_limit ||
        typeof input.max_teams !== 'number' ||
        typeof input.min_team_members !== 'number' ||
        input.max_teams >= input.min_team_members,
      'Maximum teams must be greater than or equal to minimum team members',
    ),
    ['max_teams'],
  ),
)

export const EditTournamentSchema = CreateTournamentSchema

function tiptapJsonMinLength(min: number, message: string) {
  return v.pipe(
    v.unknown(),
    v.check((value) => tiptapJsonToText(value).length >= min, message),
  )
}

export const CreateRoundSchema = v.pipe(
  v.object({
    name: v.pipe(v.string(), v.minLength(1, 'Name is required')),
    description: tiptapJsonMinLength(10, 'Description must be at least 10 characters long'),
    passing_count: v.pipe(v.number(), v.minValue(1, 'Minimum 1 team shoud pass')),
    tech_requirements: tiptapJsonMinLength(
      10,
      'Technical requirements must be at least 10 characters long',
    ),
    must_have_requirements: tiptapJsonMinLength(
      10,
      'Must have must be at least 10 characters long',
    ),
    criteria: v.pipe(
      v.array(
        v.object({
          id: v.string(),
          name: v.pipe(v.string(), v.minLength(1, 'Criterion name is required')),
          description: v.pipe(
            v.string(),
            v.check(
              (value) => value.trim().length > 0,
              'Criterion description is required.',
            ),
          ),
          max_score: v.pipe(
            v.number('must be a number'),
            v.minValue(1, 'Max score must be at least 1'),
          ),
        }),
      ),
      v.minLength(1, 'At least one criterion is required'),
    ),

    start_date: v.date('Start date is required'),
    start_time: TimeSchema,
    end_date: v.date('End date is required'),
    end_time: TimeSchema,
  }),

  v.forward(
    v.partialCheck(
      [['start_date'], ['start_time'], ['end_date'], ['end_time']],
      (input) =>
        combineDateAndTime(input.end_date, input.end_time) >
        combineDateAndTime(input.start_date, input.start_time),
      'End date/time must be after start date/time',
    ),
    ['end_date'],
  ),
)

export const EditRoundSchema = CreateRoundSchema

const webUrl = (requiredMessage: string, formatMessage: string, protocolMessage: string) =>
  v.pipe(
    v.string(),
    v.nonEmpty(requiredMessage),
    v.url(formatMessage),
    v.check((value) => {
      try {
        return ['http:', 'https:'].includes(new URL(value).protocol)
      } catch {
        return false
      }
    }, protocolMessage),
  )

const githubRepositoryUrl = webUrl(
  'GitHub repository URL is required',
  'Invalid GitHub repository URL format',
  'GitHub repository URL must use http:// or https://',
)

const isGithubRepositoryUrl = (value: string) => {
  try {
    const url = new URL(value)
    return (
      url.protocol === 'https:' &&
      url.hostname.toLowerCase() === 'github.com' &&
      !url.username &&
      !url.password &&
      !url.search &&
      !url.hash &&
      /^\/[\w-]+\/[\w-]+(?:\/tree\/[\w-]+)?\/?$/.test(url.pathname)
    )
  } catch {
    return false
  }
}

export const SubmitRoundSchema = v.object({
  github_url: v.pipe(
    githubRepositoryUrl,
    v.check(
      isGithubRepositoryUrl,
      'Enter a GitHub URL in the format https://github.com/owner/repository or https://github.com/owner/repository/tree/branch.',
    ),
  ),
  demo_video_url: webUrl(
    'Demo URL is required',
    'Invalid Demo URL format',
    'Demo URL must use http:// or https://',
  ),

  description: v.pipe(
    v.string('Description is required'),
    v.nonEmpty('Description cannot be empty'),
    v.minLength(10, 'Description must be at least 10 characters long'),
    v.maxLength(500, 'Description must not exceed 500 characters'),
  ),
})

export const EditSubmissionSchema = SubmitRoundSchema

export const EditEventSchema = v.object({
  title: v.pipe(
    v.string('Title is required'),
    v.nonEmpty('Title cannot be empty'),
    v.minLength(3, 'Title must be at least 3 characters long'),
    v.maxLength(100, 'Title must not exceed 100 characters'),
  ),
  description: v.pipe(
    v.string('Description is required'),
    v.nonEmpty('Description cannot be empty'),
    v.minLength(10, 'Description must be at least 10 characters long'),
    v.maxLength(500, 'Description must not exceed 500 characters'),
  ),
  startDate: v.pipe(v.date('Start date is required')),
  startTime: v.pipe(
    TimeSchema,
    v.custom((value) => value != null, 'Start time is required'),
  ),
})

export const AddEventSchema = v.object({
  title: v.pipe(
    v.string('Title is required'),
    v.nonEmpty('Title cannot be empty'),
    v.minLength(3, 'Title must be at least 3 characters long'),
    v.maxLength(100, 'Title must not exceed 100 characters'),
  ),

  description: v.pipe(
    v.string('Description is required'),
    v.nonEmpty('Description cannot be empty'),
    v.minLength(5, 'Description must be at least 5 characters long'),
    v.maxLength(500, 'Description must not exceed 500 characters'),
  ),

  start_date: v.pipe(v.date('Start date is required')),
  start_time: TimeSchema,
})
