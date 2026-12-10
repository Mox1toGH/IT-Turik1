import * as v from 'valibot'

const TeamTelegramSchema = v.union([
  v.literal(''),
  v.pipe(
    v.string(),
    v.regex(
      /^@?[A-Za-z][A-Za-z0-9_]{4,31}$/,
      'must be 5-32 characters, start with a letter, letters/digits/_',
    ),
  ),
])

const TeamDiscordSchema = v.union([
  v.literal(''),
  v.pipe(
    v.string(),
    v.regex(
      /^@?(?=.{2,32}$)[A-Za-z0-9._]+(?:#[0-9]{4})?$/,
      'must be 2-32 characters, letters/digits/._ with optional #1234',
    ),
  ),
])

export const CreateTeamSchema = v.pipe(
  v.object({
    name: v.pipe(v.string(), v.minLength(1, 'Team name cannot be empty')),
    email: v.pipe(v.string(), v.email('Invalid email')),
    organization: v.string(),
    age_category: v.picklist(['younger', 'older'], 'Select the team age category'),
    contact_telegram: TeamTelegramSchema,
    contact_discord: TeamDiscordSchema,
    // At least one team contact channel is required.
    is_public: v.boolean(),
    member_ids: v.array(v.number()),
  }),
  v.forward(
    v.check(
      (input) => Boolean(input.contact_telegram.trim() || input.contact_discord.trim()),
      'Add at least one social contact: Discord or Telegram',
    ),
    ['contact_telegram'],
  ),
)

export const EditTeamSchema = v.object({
  email: v.pipe(v.string(), v.email('Invalid email')),
  name: v.pipe(v.string(), v.minLength(1, 'Team name cannot be empty')),
  organization: v.pipe(v.string()),
  contact_telegram: v.union([
    v.literal(''),
    v.pipe(
      v.string(),
      v.regex(
        /^@?[A-Za-z][A-Za-z0-9_]{4,31}$/,
        'must be 5–32 characters, start with a letter, letters/digits/_',
      ),
    ),
  ]),
  contact_discord: v.union([
    v.literal(''),
    v.pipe(
      v.string(),
      v.regex(
        /^@?(?=.{2,32}$)[A-Za-z0-9._]+(?:#[0-9]{4})?$/,
        'must be 2-32 characters, letters/digits/._ with optional #1234',
      ),
    ),
  ]),
})

export const CreateTeamStep1Schema = v.object({
  name: v.pipe(v.string(), v.minLength(1, 'Team name cannot be empty')),
  email: v.pipe(v.string(), v.email('Invalid email')),
  age_category: v.picklist(['younger', 'older'], 'Select the team age category'),
  is_public: v.boolean(),
})

export const CreateTeamStep2Schema = v.pipe(
  v.object({
    contact_telegram: TeamTelegramSchema,
    contact_discord: TeamDiscordSchema,
  }),
  v.forward(
    v.check(
      (input) => Boolean(input.contact_telegram.trim() || input.contact_discord.trim()),
      'Add at least one social contact: Discord or Telegram',
    ),
    ['contact_telegram'],
  ),
)

export function validateCreateTeamStep(step: number, values: unknown) {
  const schema = step === 0 ? CreateTeamStep1Schema : CreateTeamStep2Schema
  const result = v.safeParse(schema, values)
  if (result.success) return {}

  const errors: Record<string, string> = {}
  for (const issue of result.issues) {
    const field = v.getDotPath(issue)
    if (field && !(field in errors)) errors[field] = issue.message
  }
  return errors
}
