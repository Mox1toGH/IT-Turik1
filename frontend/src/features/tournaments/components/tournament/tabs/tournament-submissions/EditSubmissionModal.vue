<template>
  <ui-modal :model-value="modelValue" @update:model-value="toggleOpen">
    <template #title>
      <h3>Edit round</h3>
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
      <ui-button @click="editRound"> <LoaderCircle v-if="isPending" class="animate-spin" :size="16" /> Save </ui-button>
    </template>
  </ui-modal>
</template>

<script setup lang="ts">
import { useUpdateSubmission } from '@/api/tournaments/tournaments'
import UiButton from '@/components/ui/UiButton'
import UiInput from '@/components/ui/UiInput'
import UiModal from '@/components/ui/UiModal'
import UiTextArea from '@/components/ui/UiTextArea'
import { LoaderCircle } from 'lucide-vue-next'
import { useForm } from '@/composables/useForm'
import { useNotification } from '@/composables/useNotification'
import { EditSubmissionSchema } from '@/schemas/tournaments.schema'

interface Form {
  github_url: string
  demo_video_url: string
  description: string
}

interface Props {
  modelValue: boolean
  tournamentId: number
  submissionId: number
  defaultValues?: Partial<Form>
}

const props = defineProps<Props>()
const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
}>()

const { showNotification } = useNotification()

const form = useForm(EditSubmissionSchema, {
  github_url: props.defaultValues?.github_url ?? '',
  demo_video_url: props.defaultValues?.demo_video_url ?? '',
  description: props.defaultValues?.description ?? '',
})
const fields = form.fields
const errors = form.errors

const { mutate: edit, isPending } = useUpdateSubmission()
const editRound = () => {
  if (!form.validate()) return

  edit(
    {
      id: props.submissionId,
      data: {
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
        showNotification('Updated successfully', 'success')
        emit('update:modelValue', false)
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
