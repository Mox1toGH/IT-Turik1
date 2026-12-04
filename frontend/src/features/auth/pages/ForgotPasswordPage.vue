<template>
  <section class="page-shell centered">
    <section class="forgot-card">
      <div class="modal-title">
        <p class="section-eyebrow">Password Recovery</p>
        <h1>Forgot your password?</h1>
      </div>

      <ui-card class="form-panel">
        <form class="forgot-form" novalidate @submit.prevent="handleSubmit">
          <label class="field">
            <span class="label">Email</span>
            <ui-input
              v-model="email"
              type="email"
              :is-invalid="!!error?.details?.email"
              autocomplete="email"
              placeholder="name@mail.com"
              required
            />
            <small v-if="error?.details?.email" class="error">{{ error.details.email }}</small>
          </label>

          <div class="footer-actions">
            <ui-button :disabled="isLoading" type="submit">
              Send reset link
              <LoaderCircle class="animate-spin" v-if="isLoading" />
            </ui-button>
          </div>
        </form>
        <p v-if="error?.message" class="error request-error">{{ error.message }}</p>
      </ui-card>
      <router-link class="back-to-sign-in" to="/login">Back to sign in</router-link>
    </section>
  </section>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'

import UiButton from '@/components/ui/UiButton'
import UiCard from '@/components/ui/UiCard'
import UiInput from '@/components/ui/UiInput'
import { useNotification } from '@/composables/useNotification'
import { LoaderCircle } from 'lucide-vue-next'
import { useRequestPasswordReset } from '@/api/accounts/accounts'

const email = ref('')

const { showNotification } = useNotification()
const {
  mutate: forgotPassword,
  isPending: isLoading,
  error,
  reset: resetRequest,
} = useRequestPasswordReset()

watch(email, () => resetRequest())

const handleSubmit = () => {
  forgotPassword(
    { data: { email: email.value } },
    {
      onSuccess: () => {
        showNotification('Password reset email sent successfully.', 'success')
      },
    },
  )
}
</script>

<style scoped>
.forgot-card {
  width: min(100%, 520px);
  display: grid;
  gap: 1rem;
}

.back-to-sign-in {
  justify-self: center;
  color: var(--primary);
  font-weight: 700;
  text-decoration: none;
}

.back-to-sign-in:hover {
  text-decoration: underline;
}

.modal-title h1 {
  margin: 0.2rem 0 0;
  color: var(--foreground);
  font-family: var(--font-display);
  font-size: var(--text-2xl);
  line-height: var(--text-2xl--line-height);
  font-weight: 800;
}

.form-panel.card {
  display: grid;
  gap: 14px;
}

.forgot-form {
  display: grid;
  gap: 0.9rem;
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

.request-error {
  margin: 0;
}

.footer-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.footer-actions .btn {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

@media (max-width: 640px) {
  .forgot-card {
    border-radius: 18px;
  }
}
</style>
