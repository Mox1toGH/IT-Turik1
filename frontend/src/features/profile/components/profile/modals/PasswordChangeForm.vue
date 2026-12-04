<template>
  <form class="password-form" novalidate @submit.prevent="handleSubmit">
    <div class="form-panel">
      <label class="field">
        <span class="label">Current password</span>
        <ui-password-field
          v-model="form.fields.value.current_password"
          :is-invalid="!!form.errors.value.current_password"
          autocomplete="current-password"
          required
          @blur="form.validateField('current_password')"
        />
        <small v-if="form.errors.value.current_password" class="error">
          {{ form.errors.value.current_password }}
        </small>
      </label>

      <div class="reset-hint">
        <span>Forgot your current password?</span>
        <ui-button
          type="button"
          variant="link"
          size="sm"
          :disabled="isSendingReset"
          @click="sendResetEmail"
        >
          <LoaderCircle class="animate-spin" v-if="isSendingReset" :size="13" />
          Send reset email
        </ui-button>
      </div>

      <label class="field">
        <span class="label">New password</span>
        <ui-password-field
          v-model="form.fields.value.new_password"
          :is-invalid="!!form.errors.value.new_password"
          autocomplete="new-password"
          required
          @blur="form.validateField('new_password')"
        />
        <small v-if="form.errors.value.new_password" class="error">
          {{ form.errors.value.new_password }}
        </small>
      </label>

      <label class="field">
        <span class="label">Confirm new password</span>
        <ui-password-field
          v-model="form.fields.value.confirm_password"
          :is-invalid="!!form.errors.value.confirm_password"
          autocomplete="new-password"
          required
          @blur="form.validateField('confirm_password')"
        />
        <small v-if="form.errors.value.confirm_password" class="error">
          {{ form.errors.value.confirm_password }}
        </small>
      </label>
    </div>

    <div class="footer-actions">
      <ui-button type="submit" :disabled="isChangingPassword">
        <LoaderCircle class="animate-spin" v-if="isChangingPassword" />
        Update password
      </ui-button>
    </div>
  </form>
</template>

<script setup lang="ts">
import UiButton from '@/components/ui/UiButton'
import UiPasswordField from '@/components/ui/UiPasswordField'
import { LoaderCircle } from 'lucide-vue-next'
import { useForm } from '@/composables/useForm'
import { useNotification } from '@/composables/useNotification'
import { ChangePasswordSchema } from '@/schemas/profile.schema'
import { useChangePassword, useRequestPasswordReset } from '@/api/accounts/accounts'

interface PasswordForm {
  current_password: string
  new_password: string
  confirm_password: string
}

const props = defineProps<{
  userEmail?: string
}>()

const emit = defineEmits<{
  saved: []
}>()

const { showNotification } = useNotification()

const form = useForm<PasswordForm>(ChangePasswordSchema, {
  current_password: '',
  new_password: '',
  confirm_password: '',
})

const { mutate: changePassword, isPending: isChangingPassword } = useChangePassword()
const { mutate: requestReset, isPending: isSendingReset } = useRequestPasswordReset()

const handleSubmit = () => {
  if (!form.validate()) return

  changePassword(
    { data: form.fields.value },
    {
      onSuccess: () => {
        showNotification('Password updated successfully.', 'success')
        form.reset()
        emit('saved')
      },
      onError: (error) => {
        for (const [field, message] of Object.entries(error?.details || {})) {
          form.setError(field, message)
        }
        if (error?.message) showNotification(error.message, 'error')
      },
    },
  )
}

const sendResetEmail = () => {
  if (!props.userEmail) {
    showNotification('Account email is missing.', 'error')
    return
  }

  requestReset(
    { data: { email: props.userEmail } },
    {
      onSuccess: () => {
        showNotification('Password reset email sent to your account email.', 'success')
      },
      onError: (error) => {
        showNotification(error?.message || 'Failed to send reset email.', 'error')
      },
    },
  )
}

defineExpose({ reset: form.reset, isSubmitting: isChangingPassword })
</script>

<style scoped>
.password-form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.form-panel {
  display: grid;
  gap: 14px;
}

.field {
  display: grid;
  gap: 6px;
}

.label {
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--muted-foreground);
}

.error {
  color: var(--destructive);
  font-size: 0.8rem;
}

.reset-hint {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.15rem 0.4rem;
  margin-top: -0.35rem;
}

.reset-hint span {
  color: var(--muted-foreground);
  font-size: var(--text-xs);
  line-height: var(--text-xs--line-height);
}

.reset-hint :deep(button) {
  width: auto;
  font-size: var(--text-xs) !important;
}

.footer-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  flex-wrap: wrap;
}

@media (max-width: 760px) {
  .footer-actions {
    flex-direction: column;
  }

  .footer-actions .btn {
    width: 100%;
  }
}
</style>
