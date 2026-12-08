<template>
  <section class="auth-page page-shell">
    <header class="auth-hero">
      <div class="auth-hero-copy">
        <div class="breadcrumb-label">
          <span>Account</span>
          <span aria-hidden="true">/</span>
          <span>Register</span>
        </div>

        <h1>Create your account</h1>
        <p class="section-subtitle">
          Get access to tournaments, team tools, and profile management.
        </p>
      </div>
    </header>

    <div class="auth-rule" aria-hidden="true"></div>

    <ui-card class="register-card">
      <div v-if="isSuccess" class="notice success">
        Registration completed. Check <strong>{{ form.fields.value.email }}</strong> to activate
        your account.
      </div>

      <form v-else novalidate class="register-form" @submit.prevent="handleStepSubmit">
        <div class="step-heading">
          <div class="step-count">Step {{ currentStep + 1 }} of {{ steps.length }}</div>
          <h2>{{ activeStep.title }}</h2>
          <p>{{ activeStep.description }}</p>
        </div>
        <div
          class="progress-track"
          role="progressbar"
          :aria-valuenow="currentStep + 1"
          aria-valuemin="1"
          :aria-valuemax="steps.length"
        >
          <span :style="{ width: `${((currentStep + 1) / steps.length) * 100}%` }"></span>
        </div>

        <div class="form-fields">
          <RegisterBasicInfoStep v-if="currentStep === 0" v-model:form="form" />
          <RegisterProfileStep v-else-if="currentStep === 1" v-model:form="form" />
          <RegisterSchoolStep v-else-if="currentStep === 2" v-model:form="form" />
          <RegisterSocialLinksStep v-else-if="currentStep === 3" v-model:form="form" />
          <RegisterRoleStep v-else-if="currentStep === 4" v-model:form="form" />
          <RegisterDiscoveryStep v-else v-model:form="form" />
        </div>

        <div class="step-actions">
          <ui-button
            v-if="currentStep > 0"
            type="button"
            variant="secondary"
            class="back-btn"
            @click="goToPreviousStep"
          >
            Back
          </ui-button>
          <ui-button type="submit" class="submit-btn" :disabled="isLoading">
            {{
              isLoading
                ? 'Creating account...'
                : currentStep === steps.length - 1
                  ? 'Create account'
                  : 'Next'
            }}
          </ui-button>
        </div>

        <GoogleAuthButton
          v-if="currentStep === 0"
          divider-label="or sign up with"
          @success="saveTokensAndRedirect"
        />
      </form>

      <template #footer>
        <p class="auth-link">
          Already have an account?
          <router-link to="/login">Sign in</router-link>
        </p>
      </template>
    </ui-card>
  </section>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import * as v from 'valibot'
import GoogleAuthButton from '@/components/shared/GoogleAuthButton.vue'
import UiButton from '@/components/ui/UiButton'
import UiCard from '@/components/ui/UiCard'
import RegisterBasicInfoStep from '../components/registration/RegisterBasicInfoStep.vue'
import RegisterDiscoveryStep from '../components/registration/RegisterDiscoveryStep.vue'
import RegisterRoleStep from '../components/registration/RegisterRoleStep.vue'
import RegisterProfileStep from '../components/registration/RegisterProfileStep.vue'
import RegisterSchoolStep from '../components/registration/RegisterSchoolStep.vue'
import RegisterSocialLinksStep from '../components/registration/RegisterSocialLinksStep.vue'
import { useNotification } from '@/composables/useNotification'
import { useForm } from '@/composables/useForm'
import { useUserStore } from '@/stores/user'
import {
  RegisterSchema,
  RegisterStep1Schema,
  RegisterStep2Schema,
  RegisterStep3Schema,
  RegisterStep4Schema,
  RegisterStep5Schema,
  RegisterStep6Schema,
} from '@/schemas/auth.schema'
import { useRegisterUser, type GoogleAuthMutationResult } from '@/api/accounts/accounts'
import { useRouter } from 'vue-router'
import type { RegisterFormValues } from '../types'

const form = useForm<RegisterFormValues>(RegisterSchema, {
  username: '',
  full_name: '',
  email: '',
  password: '',
  role: 'team',
  activation_code: '',
  phone: '',
  city: '',
  school_name: '',
  gender: '',
  contact_discord: '',
  contact_telegram: '',
  discovery_source: [],
})

const steps = [
  { title: 'Account details', description: 'Choose your username and secure your account.' },
  { title: 'Personal information', description: 'Tell us a little about yourself.' },
  { title: 'School details', description: 'Tell us where you study.' },
  { title: 'Social links', description: 'Add at least one way for your team to contact you.' },
  {
    title: 'Choose your role',
    description: 'Select your platform role and provide a code if needed.',
  },
  {
    title: 'How you found us',
    description: 'Let us know how you heard about Star for Life Ukraine.',
  },
]
const stepSchemas = [
  RegisterStep1Schema,
  RegisterStep2Schema,
  RegisterStep3Schema,
  RegisterStep4Schema,
  RegisterStep5Schema,
  RegisterStep6Schema,
]
const stepFields: Array<Array<keyof RegisterFormValues>> = [
  ['username', 'email', 'password'],
  ['full_name', 'phone', 'gender'],
  ['city', 'school_name'],
  ['contact_discord', 'contact_telegram'],
  ['role', 'activation_code'],
  ['discovery_source'],
]

const currentStep = ref(0)
const activeStep = computed(() => steps[currentStep.value]!)
const storage = useUserStore()
const router = useRouter()
const { showNotification } = useNotification()
const { mutate: register, isPending: isLoading, isSuccess } = useRegisterUser()

function validateStep() {
  const fieldNames = stepFields[currentStep.value]!
  const nextErrors = { ...form.errors.value }
  for (const field of fieldNames) delete nextErrors[field]
  form.errors.value = nextErrors

  const result = v.safeParse(stepSchemas[currentStep.value]!, form.fields.value)
  if (result.success) return true

  for (const issue of result.issues) {
    const field = v.getDotPath(issue)
    if (field && fieldNames.some((fieldName) => fieldName === field)) {
      form.setError(field, issue.message)
    }
  }
  return false
}

function goToPreviousStep() {
  if (currentStep.value > 0) currentStep.value -= 1
}

function handleStepSubmit() {
  if (!validateStep()) return
  if (currentStep.value < steps.length - 1) {
    currentStep.value += 1
    return
  }

  const result = v.safeParse(RegisterSchema, form.fields.value)
  if (!result.success) {
    form.validate()
    return
  }

  register(
    { data: { ...result.output, activation_code: result.output.activation_code || null } },
    {
      onError: (error) => {
        for (const [field, message] of Object.entries(error.details || {})) {
          form.setError(field, message)
        }

        showNotification(error.message, 'error')
      },
    },
  )
}

function saveTokensAndRedirect(data: GoogleAuthMutationResult) {
  storage.setSession({ authenticated: true, onboarding_required: data.onboarding_required })
  router.push('/')
}
</script>

<style scoped>
.auth-page {
  gap: 1.4rem;
}

.auth-hero {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 1.5rem;
}

.auth-hero-copy {
  min-width: 0;
}

.auth-link {
  margin: 1rem 0 0;
  color: var(--muted-foreground);
  text-align: center;
  font-size: var(--text-sm);
  line-height: var(--text-sm--line-height);
}

.auth-link a {
  color: var(--primary);
  font-weight: 700;
}

.breadcrumb-label {
  display: inline-flex;
  align-items: center;
  gap: 0.7rem;
  margin-bottom: 0.75rem;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
  line-height: var(--text-sm--line-height);
  font-weight: 800;
  letter-spacing: 0.16em;
  text-transform: uppercase;
}

.auth-hero h1 {
  margin: 0;
  max-width: 760px;
  color: var(--foreground);
  font-size: var(--text-4xl);
  line-height: var(--text-4xl--line-height);
  font-family: var(--font-display);
  font-weight: 800;
}

.auth-hero .section-subtitle {
  margin: 0.45rem 0 0;
  max-width: 780px;
  font-size: var(--text-base);
  line-height: var(--text-base--line-height);
}

.auth-rule {
  height: 1px;
  margin: 0.7rem 0 0.9rem;
  background: var(--border);
}

.register-card {
  min-width: 0;
}

.register-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.step-heading {
  display: grid;
  gap: 0.3rem;
}

.step-heading h2,
.step-heading p {
  margin: 0;
}

.step-heading h2 {
  font-family: var(--font-display);
  font-size: var(--text-xl);
}

.step-heading p,
.step-count {
  color: var(--muted-foreground);
  font-size: var(--text-sm);
}

.step-count {
  font-weight: 700;
}

.progress-track {
  height: 4px;
  overflow: hidden;
  border-radius: 999px;
  background: var(--border);
}

.progress-track span {
  display: block;
  height: 100%;
  background: var(--primary);
  transition: width 0.2s ease;
}

.form-fields {
  padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border);
}

.step-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 0.75rem;
}

@media (max-width: 760px) {
  .auth-page {
    padding: 1rem 1rem 2rem;
  }

  .auth-hero {
    align-items: stretch;
    flex-direction: column;
    gap: 1rem;
  }

  .auth-hero h1 {
    font-size: var(--text-3xl);
    line-height: var(--text-3xl--line-height);
  }

  .auth-hero .section-subtitle {
    font-size: var(--text-sm);
    line-height: var(--text-sm--line-height);
  }
}
</style>
