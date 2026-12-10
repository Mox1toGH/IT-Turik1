<template>
  <section class="team-create-page page-shell">
    <page-back-link to="/teams" label="Back to teams" />
    <header class="create-hero">
      <div>
        <h1>Create new team</h1>
        <p class="section-subtitle">Add the team details and choose members to invite.</p>
      </div>
    </header>

    <form class="team-form" novalidate @submit.prevent="handleStepSubmit">
      <div class="step-heading">
        <div class="step-count">Step {{ currentStep + 1 }} of 3</div>
        <h2>{{ stepInfo[currentStep]?.title ?? '-' }}</h2>
        <p>{{ stepInfo[currentStep]?.description ?? '-' }}</p>
      </div>
      <div
        class="progress-track"
        role="progressbar"
        :aria-valuenow="currentStep + 1"
        aria-valuemin="1"
        aria-valuemax="3"
      >
        <span :style="{ width: `${((currentStep + 1) / 3) * 100}%` }"></span>
      </div>
      <ui-card class="team-form-panel">
        <TeamCreateDetailsStep v-if="currentStep === 0" v-model:form="teamForm.form" />
        <TeamCreateSocialStep v-else-if="currentStep === 1" v-model:form="teamForm.form" />
        <TeamCreateMembersStep
          v-else
          v-model:form="teamForm.form"
          :users="teamForm.createCandidateUsers.value ?? []"
          :is-loading="teamForm.isLoadingUsers.value"
          :is-error="isLoadingError"
        />
      </ui-card>

      <div class="form-actions">
        <ui-button v-if="currentStep > 0" type="button" variant="secondary" @click="currentStep--"
          >Back</ui-button
        >
        <ui-button :disabled="teamForm.isCreatingTeam.value" type="submit" size="lg">
          <LoaderCircle class="animate-spin" v-if="teamForm.isCreatingTeam.value" />
          {{
            teamForm.isCreatingTeam.value
              ? 'Creating...'
              : currentStep === 2
                ? 'Create team'
                : 'Next'
          }}
        </ui-button>
      </div>
    </form>
  </section>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import PageBackLink from '@/components/shared/PageBackLink.vue'
import UiButton from '@/components/ui/UiButton'
import UiCard from '@/components/ui/UiCard'
import { LoaderCircle } from 'lucide-vue-next'
import { useTeamCreateForm } from '../composables/useTeamCreateForm'
import TeamCreateDetailsStep from '../components/registration/TeamCreateDetailsStep.vue'
import TeamCreateSocialStep from '../components/registration/TeamCreateSocialStep.vue'
import TeamCreateMembersStep from '../components/registration/TeamCreateMembersStep.vue'
import { validateCreateTeamStep } from '@/schemas/teams.schema'

const teamForm = useTeamCreateForm()
const currentStep = ref(0)
const stepInfo = [
  { title: 'Team details', description: 'Set up your team identity and choose who can find you.' },
  { title: 'Social links', description: 'Add at least one way for your team to be contacted.' },
  { title: 'Initial members', description: 'Invite members to join your team.' },
]
function handleStepSubmit() {
  if (currentStep.value < 2) {
    const errors = validateCreateTeamStep(currentStep.value, teamForm.form.fields.value)
    teamForm.form.errors.value = errors
    if (Object.keys(errors).length) return

    currentStep.value += 1
    return
  }

  teamForm.handleFormSubmit()
}

const isLoadingError = computed(
  () => teamForm.isLoadingError.value && teamForm.createCandidateUsers.value === undefined,
)
</script>

<style scoped>
.team-create-page {
  gap: 2rem;
}

.create-hero {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1.5rem;
}

.create-hero h1 {
  margin: 0.35rem 0 0;
  color: var(--foreground);
  font-family: var(--font-display);
  font-size: var(--text-4xl);
  line-height: var(--text-4xl--line-height);
  font-weight: 800;
}

.create-hero .section-subtitle {
  max-width: 680px;
  margin: 0.45rem 0 0;
}

.team-form {
  display: flex;
  flex-direction: column;
  gap: 2rem;
  min-width: 0;
  width: 100%;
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
.form-actions {
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 760px) {
  .team-create-page {
    padding: 1rem 1rem 2rem;
  }

  .create-hero {
    flex-direction: column;
    align-items: flex-start;
  }

  .create-hero h1 {
    font-size: var(--text-3xl);
    line-height: var(--text-3xl--line-height);
  }

  .form-actions {
    flex-direction: column-reverse;
    align-items: stretch;
  }
}
</style>
