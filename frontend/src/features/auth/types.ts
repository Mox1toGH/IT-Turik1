import type { UserRole } from '@/api/backendAPINinja.schemas'
import { DiscoverySourceOptions } from '@/schemas/auth.schema'

export interface RegisterFormValues {
  username: string
  full_name: string
  email: string
  password: string
  role: UserRole
  activation_code?: string
  phone: string
  region: string
  school_name: string
  gender: 'female' | 'male' | ''
  school_grade: string
  benefits: string[]
  benefits_other: string
  contact_discord: string
  contact_telegram: string
  discovery_source: (typeof DiscoverySourceOptions)[number][]
}
