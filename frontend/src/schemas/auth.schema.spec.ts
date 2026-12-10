import { describe, expect, it } from 'vitest'
import * as v from 'valibot'
import {
  DiscoverySourceOptions,
  GradeOptions,
  RegionOptions,
  ResidenceOptions,
  RegisterSchema,
  RegisterStep1Schema,
  RegisterStep2Schema,
  RegisterStep3Schema,
  RegisterStep4Schema,
  RegisterStep5Schema,
  RegisterStep6Schema,
} from './auth.schema'

describe('registration schemas', () => {
  it('keeps username, email, and password together in the first step', () => {
    expect(
      v.safeParse(RegisterStep1Schema, {
        username: 'sample_user',
        email: 'sample@example.com',
        password: 'StrongPass123!',
      }).success,
    ).toBe(true)
    expect(
      v.safeParse(RegisterStep1Schema, {
        username: '',
        email: 'sample@example.com',
        password: 'StrongPass123!',
      }).success,
    ).toBe(false)
  })

  it('requires one predefined region and a full school name without abbreviations', () => {
    expect(v.safeParse(RegisterStep3Schema, { region: '', school_name: '   ' }).success).toBe(false)
    expect(
      v.safeParse(RegisterStep3Schema, { region: [RegionOptions[0]], school_name: 'School' })
        .success,
    ).toBe(false)
    expect(
      v.safeParse(RegisterStep3Schema, {
        region: ResidenceOptions.displaced,
        school_name: 'Official School Name',
      }).success,
    ).toBe(true)
    const result = v.safeParse(RegisterStep3Schema, {
      region: RegionOptions[0],
      school_name: '  Official School Name  ',
    })
    expect(result.success).toBe(true)
    if (result.success) expect(result.output.school_name).toBe('Official School Name')
  })

  it('validates captain benefits and requires a description for other benefits', () => {
    const base = {
      full_name: 'Sample User',
      phone: '+380501234567',
      gender: 'female',
      school_grade: GradeOptions[0],
    }

    expect(
      v.safeParse(RegisterStep2Schema, { ...base, benefits: [], benefits_other: '' }).success,
    ).toBe(false)
    expect(
      v.safeParse(RegisterStep2Schema, { ...base, benefits: ['none'], benefits_other: '' }).success,
    ).toBe(true)
    expect(
      v.safeParse(RegisterStep2Schema, {
        ...base,
        benefits: ['none', 'large_family'],
        benefits_other: '',
      }).success,
    ).toBe(false)
    expect(
      v.safeParse(RegisterStep2Schema, { ...base, benefits: ['other'], benefits_other: '  ' })
        .success,
    ).toBe(false)
    expect(
      v.safeParse(RegisterStep2Schema, {
        ...base,
        benefits: ['other'],
        benefits_other: 'Housing support',
      }).success,
    ).toBe(true)
  })

  it('requires at least one social contact', () => {
    expect(
      v.safeParse(RegisterStep4Schema, { contact_discord: '', contact_telegram: '  ' }).success,
    ).toBe(false)
    expect(
      v.safeParse(RegisterStep4Schema, { contact_discord: '', contact_telegram: '@player' })
        .success,
    ).toBe(true)
    expect(
      v.safeParse(RegisterStep4Schema, { contact_discord: 'player', contact_telegram: '' }).success,
    ).toBe(true)
  })

  it('requires a valid discovery source', () => {
    expect(v.safeParse(RegisterStep6Schema, { discovery_source: [] }).success).toBe(false)
    expect(
      v.safeParse(RegisterStep6Schema, {
        discovery_source: [DiscoverySourceOptions[0], DiscoverySourceOptions[1]],
      }).success,
    ).toBe(true)
  })

  it('requires a code for restricted roles and parses a complete registration', () => {
    expect(
      v.safeParse(RegisterStep5Schema, { role: 'organizer', activation_code: '' }).success,
    ).toBe(false)
    expect(
      v.safeParse(RegisterStep5Schema, { role: 'organizer', activation_code: 'CODE-123' }).success,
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
        region: RegionOptions[0],
        school_name: 'Sample School',
        gender: 'female',
        school_grade: GradeOptions[0],
        benefits: ['none'],
        benefits_other: '',
        contact_discord: '',
        contact_telegram: 'sample_user',
        discovery_source: [DiscoverySourceOptions[0], DiscoverySourceOptions[1]],
      }).success,
    ).toBe(true)
  })
})
