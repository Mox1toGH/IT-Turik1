<template>
  <div class="register-fields">
    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Username</span>
        <small class="form-hint">This is your unique name for signing in and being found.</small>
      </div>
      <ui-input
        v-model="form.fields.value.username"
        autocomplete="username"
        placeholder="johndoe"
        required
        :is-invalid="!!form.errors.value.username"
        @blur="form.validateField('username')"
      />
      <small v-if="form.errors.value.username" class="text-error">{{
        form.errors.value.username
      }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Full name</span>
        <small class="form-hint">Your name helps teammates and organizers recognize you.</small>
      </div>
      <ui-input
        v-model="form.fields.value.full_name"
        autocomplete="name"
        placeholder="Jane Doe"
        required
        :is-invalid="!!form.errors.value.full_name"
        @blur="form.validateField('full_name')"
      />
      <small v-if="form.errors.value.full_name" class="text-error">{{
        form.errors.value.full_name
      }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Email</span>
        <small class="form-hint">We’ll send your account activation link to this address.</small>
      </div>
      <ui-input
        v-model="form.fields.value.email"
        autocomplete="email"
        placeholder="name@mail.com"
        required
        :is-invalid="!!form.errors.value.email"
        @blur="form.validateField('email')"
      />
      <small v-if="form.errors.value.email" class="text-error">{{ form.errors.value.email }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Password</span>
        <small class="form-hint">
          Use at least 8 characters with uppercase, lowercase, a number, and a symbol.
        </small>
      </div>
      <ui-password-field
        v-model="form.fields.value.password"
        autocomplete="new-password"
        placeholder="********"
        required
        :is-invalid="!!form.errors.value.password"
        @blur="form.validateField('password')"
      />
      <small v-if="form.errors.value.password" class="text-error">{{
        form.errors.value.password
      }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Phone</span>
        <small class="form-hint"
          >We use this to contact you about your account or activities.</small
        >
      </div>
      <phone-field
        v-model="form.fields.value.phone"
        :is-invalid="!!form.errors.value.phone"
        @blur="form.validateField('phone')"
      />
      <small class="form-hint">Ukrainian number, e.g. +380 50 123 45 67.</small>
      <small v-if="form.errors.value.phone" class="text-error">{{ form.errors.value.phone }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">City</span>
        <small class="form-hint">
          Your city helps us understand where our participants are based.
        </small>
      </div>
      <ui-input
        v-model="form.fields.value.city"
        autocomplete="address-level2"
        placeholder="Kyiv"
        required
        :is-invalid="!!form.errors.value.city"
        @blur="form.validateField('city')"
      />
      <small v-if="form.errors.value.city" class="text-error">{{ form.errors.value.city }}</small>
    </label>

    <div class="choice-group" role="group" aria-labelledby="gender-label">
      <div class="form-field-heading">
        <span id="gender-label" class="form-label">Gender</span>
        <small class="form-hint">
          Choose how you identify so we can address you appropriately.
        </small>
      </div>
      <RadioGroupRoot
        v-model="form.fields.value.gender"
        class="choice-list"
        name="gender"
        required
        aria-label="Gender"
      >
        <div class="choice-option">
          <RadioGroupItem value="female" aria-label="Female" class="radio-control">
            <RadioGroupIndicator class="radio-indicator" />
          </RadioGroupItem>
          <span>Female</span>
        </div>
        <div class="choice-option">
          <RadioGroupItem value="male" aria-label="Male" class="radio-control">
            <RadioGroupIndicator class="radio-indicator" />
          </RadioGroupItem>
          <span>Male</span>
        </div>
      </RadioGroupRoot>
      <small v-if="form.errors.value.gender" class="text-error">{{
        form.errors.value.gender
      }}</small>
    </div>
  </div>
</template>

<script setup lang="ts">
import PhoneField from '@/components/shared/PhoneField.vue'
import UiInput from '@/components/ui/UiInput'
import UiPasswordField from '@/components/ui/UiPasswordField'
import type { UseFormReturn } from '@/composables/useForm'
import type { RegisterFormValues } from '../../types'
import { RadioGroupIndicator, RadioGroupItem, RadioGroupRoot } from 'reka-ui'

const form = defineModel<UseFormReturn<RegisterFormValues>>('form', { required: true })
</script>

<style scoped>
.register-fields {
  display: flex;
  flex-direction: column;
  gap: 1.1rem;
}

.form-hint {
  margin: 0;
}

.choice-group {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.choice-list {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
}

.choice-option {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  color: var(--foreground);
}

.radio-control {
  display: inline-flex;
  flex: 0 0 1.1rem;
  align-items: center;
  justify-content: center;
  width: 1.1rem;
  height: 1.1rem;
  margin-top: 0.1rem;
  padding: 0;
  border: 1px solid var(--border-strong);
  border-radius: 50%;
  background: var(--input);
  cursor: pointer;
}

.radio-control[data-state='checked'] {
  border-color: var(--primary);
}

.radio-control:focus-visible {
  outline: 2px solid var(--ring);
  outline-offset: 2px;
}

.radio-indicator {
  width: 0.55rem;
  height: 0.55rem;
  border-radius: 50%;
  background: var(--primary);
}
</style>
