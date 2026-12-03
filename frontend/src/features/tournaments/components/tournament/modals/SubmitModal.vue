<template>
  <ui-modal :model-value="modelValue" @update:model-value="toggleOpen">
    <template #title>
      <h3>Submit round</h3>
    </template>

    <form class="submit-form" novalidate>
      <label class="form-item">
        <p class="form-label">GitHub repository URL (required)</p>
        <ui-input
          v-model="fields.github_url"
          placeholder="https://github.com/owner/repository"
          :is-invalid="!!errors.github_url"
          @blur="form.validateField('github_url')"
        />
        <small class="form-hint">Link to a public GitHub repository.</small>
        <small v-if="errors.github_url" class="text-error">{{
          errors.github_url
        }}</small>
      </label>

      <label class="form-item">
        <p class="form-label">Demo URL (required)</p>
        <ui-input
          v-model="fields.demo_video_url"
          placeholder="https://your-demo.example"
          :is-invalid="!!errors.demo_video_url"
          @blur="form.validateField('demo_video_url')"
        />
        <small class="form-hint">Link to a running demo. Use http:// or https://.</small>
        <small v-if="errors.demo_video_url" class="text-error">{{
          errors.demo_video_url
        }}</small>
      </label>

      <label class="form-item">
        <p class="form-label">Description (required)</p>
        <ui-text-area
          v-model="fields.description"
          placeholder="Describe what you built and how to try it."
          :is-invalid="!!errors.description"
          @blur="form.validateField('description')"
        />
        <small class="form-hint">Enter 10 to 500 characters.</small>
        <small v-if="errors.description" class="text-error">{{
          errors.description
        }}</small>
      </label>
    </form>

    <template #footer>
      <ui-button variant="secondary" @click="toggleClose"> Close </ui-button>
      <ui-button :disabled="isPending" @click="submitRound">
        <LoaderCircle v-if="isPending" class="animate-spin" :size="16" /> Submit
      </ui-button>
    </template>
  </ui-modal>
</template>

<script setup lang="ts">
import { useCreateSubmission } from '@/api/tournaments/tournaments'
import UiButton from '@/components/ui/UiButton'
import UiInput from '@/components/ui/UiInput'
import UiModal from '@/components/ui/UiModal'
import UiTextArea from '@/components/ui/UiTextArea'
import { LoaderCircle } from 'lucide-vue-next'
import { useForm } from '@/composables/useForm'
import { useNotification } from '@/composables/useNotification'
import { SubmitRoundSchema } from '@/schemas/tournaments.schema'
import { useRoute, useRouter } from 'vue-router'

interface Props {
  modelValue: boolean
  roundId: number
  roundName: string
  tournamentId: number
}

const props = defineProps<Props>()
const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
}>()
const { showNotification } = useNotification()
const route = useRoute()
const router = useRouter()

const form = useForm(SubmitRoundSchema, {
  github_url: '',
  demo_video_url: '',
  description: '',
})
const fields = form.fields
const errors = form.errors

const { mutate: submit, isPending } = useCreateSubmission()
const submitRound = () => {
  if (!form.validate()) return
  if (!props.roundId || props.roundId <= 0) {
    showNotification('Round is not selected', 'error')
    return
  }

  submit(
    {
      data: {
        round: props.roundId,
        ...form.fields.value,
      },
    },
    {
      onError: (error) => {
        const fieldErrors = Object.entries(error?.details || {})
        for (const [field, message] of fieldErrors) {
          form.setError(field, message)
        }

        const firstError = fieldErrors[0]
        const fieldLabels: Record<string, string> = {
          github_url: 'GitHub repository URL',
          demo_video_url: 'Demo URL',
          description: 'Description',
        }
        showNotification(
          firstError
            ? `${fieldLabels[firstError[0]] ?? firstError[0]}: ${firstError[1]}`
            : error?.message,
          'error',
        )
      },

      onSuccess() {
        showNotification(`Submission sent for ${props.roundName}`, 'success')
        form.reset()
        emit('update:modelValue', false)
        void router.replace({
          query: {
            ...route.query,
            section: 'submissions',
          },
        })
      },
    },
  )
}

const toggleOpen = () => {
  emit('update:modelValue', !props.modelValue)
}

const toggleClose = () => {
  toggleOpen()
  form.reset()
}
</script>

<style scoped>
.submit-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.form-hint {
  color: var(--muted-foreground);
  font-size: var(--text-xs);
}
</style>
