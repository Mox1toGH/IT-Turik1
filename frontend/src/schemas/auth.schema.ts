import type { UserRole } from '@/shared/types/user'
import * as v from 'valibot'
import { PhoneSchema } from './phone.schema'

export const PasswordSchema = v.pipe(
  v.string(),
  v.minLength(8, 'Password must be at least 8 characters'),
  v.regex(/[A-Z]/, 'Password must contain at least one uppercase letter'),
  v.regex(/[a-z]/, 'Password must contain at least one lowercase letter'),
  v.regex(/[0-9]/, 'Password must contain at least one number'),
  v.regex(/[!@#$%^&*(),.?":{}|<>]/, 'Password must contain at least one special character'),
)

export const LoginSchema = v.object({
  username: v.pipe(v.string(), v.minLength(1, 'Username cannot be empty')),
  password: v.pipe(v.string(), v.minLength(1, 'Password cannot be empty')),
})

const UsernameSchema = v.pipe(
  v.string(),
  v.minLength(3, 'Username must be at least 3 characters.'),
  v.regex(/^[A-Za-z0-9@.+_-]+$/, 'Use letters, numbers, and @ . + - _ only.'),
)

const FullNameSchema = v.pipe(v.string(), v.minLength(1, 'Full name cannot be empty'))
const EmailSchema = v.pipe(v.string(), v.email('Invalid email'))
export const RegionOptions = [
  'АР Крим',
  'Київська',
  'Тернопільська',
  'Вінницька',
  'Кіровоградська',
  'Харківська',
  'Волинська',
  'Луганська',
  'Херсонська',
  'Дніпропетровська',
  'Львівська',
  'Хмельницька',
  'Донецька',
  'Миколаївська',
  'Черкаська',
  'Житомирська',
  'Одеська',
  'Чернівецька',
  'Закарпатська',
  'Полтавська',
  'Чернігівська',
  'Запорізька',
  'Рівненська',
  'Івано-Франківська',
  'Сумська',
] as const
export const ResidenceOptions = {
  displaced: 'Тимчасово перебуваю не за основним місцем проживання (ВПО)',
  abroad: 'Проживаю за кордоном',
} as const
export const RegionFieldOptions = [
  ...RegionOptions,
  ResidenceOptions.displaced,
  ResidenceOptions.abroad,
] as const
const RegionSchema = v.picklist(RegionFieldOptions, 'Select a region or residence option.')
const SchoolNameSchema = v.pipe(
  v.string(),
  v.trim(),
  v.minLength(1, 'Enter the full school name without abbreviations.'),
  v.maxLength(255, 'School name must be at most 255 characters.'),
)
const RoleSchema = v.picklist<UserRole[]>(['admin', 'jury', 'organizer', 'team'])
const OptionalActivationCodeSchema = v.optional(v.string())
const GenderSchema = v.picklist(['female', 'male'], 'Select female or male.')
export const GradeOptions = ['5', '6', '7', '8', '9', '10', '11'] as const
export const BenefitOptions = [
  'none',
  'large_family',
  'low_income_family',
  'single_parent',
  'child_with_disability',
  'fallen_service_member_family',
  'military_combatant_family',
  'foster_family',
  'other',
] as const
const BenefitsSchema = v.pipe(
  v.array(v.picklist(BenefitOptions)),
  v.minLength(1, 'Select at least one option.'),
)

export const DiscoverySourceOptions = [
  'Від друзів або однокласників',
  'Від батьків',
  'Із соціальних мереж Star for Life Ukraine',
  'Від громадської або благодійної організації',
  'З інших соціальних мереж або інформаційних ресурсів',
  'Раніше брав(-ла) участь у програмах Star for Life Ukraine',
  'Від учителя/представника школи',
] as const

const DiscoverySourceSchema = v.pipe(
  v.array(v.picklist(DiscoverySourceOptions)),
  v.minLength(1, 'Select at least one way you heard about us.'),
)

export const RegisterStep1Schema = v.object({
  username: UsernameSchema,
  email: EmailSchema,
  password: PasswordSchema,
})

export const RegisterStep2Schema = v.pipe(
  v.object({
    full_name: FullNameSchema,
    phone: PhoneSchema,
    gender: GenderSchema,
    school_grade: v.picklist(GradeOptions, 'Select your school grade.'),
    benefits: v.pipe(
      BenefitsSchema,
      v.check(
        (benefits) => !benefits.includes('none') || benefits.length === 1,
        'No benefits cannot be combined with other options.',
      ),
    ),
    benefits_other: v.pipe(
      v.string(),
      v.maxLength(500, 'Other benefits must be at most 500 characters.'),
    ),
  }),
  v.forward(
    v.check(
      (input) => !input.benefits.includes('other') || Boolean(input.benefits_other.trim()),
      'Describe the other benefit.',
    ),
    ['benefits_other'],
  ),
)

export const RegisterStep3Schema = v.object({
  region: RegionSchema,
  school_name: SchoolNameSchema,
})

export const RegisterStep4Schema = v.pipe(
  v.object({
    contact_discord: v.string(),
    contact_telegram: v.string(),
  }),
  v.forward(
    v.check(
      (input) => Boolean(input.contact_discord.trim() || input.contact_telegram.trim()),
      'Add at least one contact method: Discord or Telegram.',
    ),
    ['contact_telegram'],
  ),
)

export const RegisterStep5Schema = v.pipe(
  v.object({
    role: RoleSchema,
    activation_code: OptionalActivationCodeSchema,
  }),
  v.forward(
    v.check(
      (input) => input.role === 'team' || Boolean(input.activation_code?.trim()),
      'Activation code is required for this role.',
    ),
    ['activation_code'],
  ),
)

export const RegisterStep6Schema = v.object({
  discovery_source: DiscoverySourceSchema,
})

export const RegisterSchema = v.intersect([
  RegisterStep1Schema,
  RegisterStep2Schema,
  RegisterStep3Schema,
  RegisterStep4Schema,
  RegisterStep5Schema,
  RegisterStep6Schema,
])

export function parseAuthSchema<TSchema extends v.GenericSchema<unknown, unknown>>(
  schema: TSchema,
  input: unknown,
) {
  const result = v.safeParse(schema, input)
  if (result.success) return { success: true as const, output: result.output }

  return {
    success: false as const,
    issues: result.issues.map((issue) => ({
      field: v.getDotPath(issue),
      message: issue.message,
    })),
  }
}
