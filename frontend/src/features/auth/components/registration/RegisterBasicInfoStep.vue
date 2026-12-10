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
        @blur="emit('usernameBlur')"
      />
      <Transition name="username-status" mode="out-in">
        <small
          v-if="currentUsernameStatus"
          :key="currentUsernameStatus"
          class="username-status"
          :class="`username-status--${currentUsernameStatus}`"
          role="status"
        >
          <LoaderCircle
            v-if="currentUsernameStatus === 'checking'"
            class="animate-spin"
            :size="16"
            aria-hidden="true"
          />
          <Check v-else-if="currentUsernameStatus === 'available'" :size="16" aria-hidden="true" />
          <X v-else :size="16" aria-hidden="true" />
          {{
            currentUsernameStatus === 'checking'
              ? 'Checking availability...'
              : currentUsernameStatus === 'available'
                ? 'Username is available.'
                : currentUsernameStatus === 'taken'
                  ? 'This username is already taken.'
                  : (props.usernameAvailability?.message ??
                    'Could not verify this username. Please try again.')
          }}
        </small>
      </Transition>
      <small
        v-if="
          form.errors.value.username &&
          currentUsernameStatus !== 'taken' &&
          currentUsernameStatus !== 'error'
        "
        class="text-error"
        >{{ form.errors.value.username }}</small
      >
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
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Check, LoaderCircle, X } from 'lucide-vue-next'
import UiInput from '@/components/ui/UiInput'
import UiPasswordField from '@/components/ui/UiPasswordField'
import type { UseFormReturn } from '@/composables/useForm'
import type { RegisterFormValues } from '../../types'

type UsernameStatus = 'checking' | 'available' | 'taken' | 'error'

const form = defineModel<UseFormReturn<RegisterFormValues>>('form', { required: true })
const props = defineProps<{
  usernameAvailability: { username: string; status: UsernameStatus; message?: string } | null
}>()
const emit = defineEmits<{ usernameBlur: [] }>()
const currentUsernameStatus = computed(() => {
  if (props.usernameAvailability?.username !== form.value.fields.value.username.trim()) return null
  return props.usernameAvailability.status
})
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

.username-status {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  font-size: var(--text-sm);
}

.username-status--checking {
  color: var(--muted-foreground);
}

.username-status--available {
  color: var(--success);
}

.username-status--taken,
.username-status--error {
  color: var(--destructive);
}

.username-status-enter-active,
.username-status-leave-active {
  transition:
    opacity 0.16s ease,
    transform 0.16s ease;
}

.username-status-enter-from,
.username-status-leave-to {
  opacity: 0;
  transform: translateY(3px) scale(0.96);
}

@media (prefers-reduced-motion: reduce) {
  .username-status-enter-active,
  .username-status-leave-active {
    transition: none;
  }
}
</style>
