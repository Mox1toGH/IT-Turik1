import { describe, expect, it } from 'vitest'
import * as v from 'valibot'
import {
  DiscoverySourceOptions,
  RegisterSchema,
  RegisterStep2Schema,
  RegisterStep3Schema,
  RegisterStep4Schema,
} from './auth.schema'

describe('registration schemas', () => {
  it('requires at least one social contact', () => {
    expect(
      v.safeParse(RegisterStep2Schema, { contact_discord: '', contact_telegram: '  ' }).success,
    ).toBe(false)
    expect(
      v.safeParse(RegisterStep2Schema, { contact_discord: '', contact_telegram: '@player' })
        .success,
    ).toBe(true)
    expect(
      v.safeParse(RegisterStep2Schema, { contact_discord: 'player', contact_telegram: '' }).success,
    ).toBe(true)
  })

  it('requires a valid discovery source', () => {
    expect(v.safeParse(RegisterStep4Schema, { discovery_source: [] }).success).toBe(false)
    expect(
      v.safeParse(RegisterStep4Schema, {
        discovery_source: [DiscoverySourceOptions[0], DiscoverySourceOptions[1]],
      }).success,
    ).toBe(true)
  })

  it('requires a code for restricted roles and parses a complete registration', () => {
    expect(
      v.safeParse(RegisterStep3Schema, { role: 'organizer', activation_code: '' }).success,
    ).toBe(false)
    expect(
      v.safeParse(RegisterStep3Schema, { role: 'organizer', activation_code: 'CODE-123' }).success,
    ).toBe(true)

    expect(
      v.safeParse(RegisterSchema, {
        username: 'sample_user',
        full_name: 'Sample User',
        email: 'sample@example.com',
        password: 'StrongPass123!',
        role: 'team',
        activation_code: '',
        phone: '+380501234567',
        city: 'Kyiv',
        gender: 'female',
        contact_discord: '',
        contact_telegram: 'sample_user',
        discovery_source: [DiscoverySourceOptions[0], DiscoverySourceOptions[1]],
      }).success,
    ).toBe(true)
  })
})
