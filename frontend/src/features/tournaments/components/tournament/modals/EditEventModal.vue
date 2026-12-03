<template>
  <ui-modal :model-value="props.modelValue" @update:model-value="toggleOpen" @close="form.reset()">
    <template #title>
      <h3>Edit event</h3>
    </template>

    <form class="edit-form" novalidate>
      <label class="form-item">
        <p class="form-label">Title</p>
        <ui-input
          v-model="form.fields.value.title"
          :is-invalid="!!form.errors.value.title"
          @blur="form.validateField('title')"
        />
        <small v-if="form.errors.value.title" class="text-error">{{
          form.errors.value.title
        }}</small>
      </label>

      <label class="form-item">
        <p class="form-label">Descriprion</p>
        <ui-text-area
          v-model="form.fields.value.description"
          :is-invalid="!!form.errors.value.description"
          @blur="form.validateField('description')"
        />
        <small v-if="form.errors.value.description" class="text-error">{{
          form.errors.value.description
        }}</small>
      </label>

      <label class="form-item">
        <p class="form-label">Start Date</p>
        <ui-date-picker
          v-model="form.fields.value.startDate"
          :is-invalid="!!form.errors.value.startDate"
          @blur="form.validateField('startDate')"
        />
        <small v-if="form.errors.value.startDate" class="text-error">{{
          form.errors.value.startDate
        }}</small>
      </label>

      <label class="form-item">
        <p class="form-label">Start Time</p>
        <ui-time-picker
          v-model="form.fields.value.startTime"
          :is-invalid="!!form.errors.value.startTime"
          @blur="form.validateField('startTime')"
        />
        <small v-if="form.errors.value.startTime" class="text-error">{{
          form.errors.value.startTime
        }}</small>
      </label>
    </form>

    <template #footer>
      <ui-button variant="secondary" @click="toggleClose"> Close </ui-button>
      <ui-button @click="editEvent"> <LoaderCircle class="animate-spin" v-if="isPending" /> Save </ui-button>
    </template>
  </ui-modal>
</template>

<script setup lang="ts">
import UiButton from '@/components/ui/UiButton'
import UiDatePicker from '@/components/ui/UiDatePicker'
import UiInput from '@/components/ui/UiInput'
import UiModal from '@/components/ui/UiModal'
import UiTimePicker from '@/components/ui/UiTimePicker'
import { useForm } from '@/composables/useForm'
import { EditEventSchema } from '@/schemas/tournaments.schema'
import { useNotification } from '@/composables/useNotification'
import { combineDateAndTime } from '@/lib/date'
import { LoaderCircle } from 'lucide-vue-next'
import UiTextArea from '@/components/ui/UiTextArea'
import { useUpdateEvent } from '@/api/tournaments/tournaments'

interface Props {
  modelValue: boolean
  eventId: number
  tournamentId: number
  title: string
  description: string
  startDate: Date | string
  eventType: 'meet' | 'event'
  link: string
}

const props = defineProps<Props>()
const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
}>()

const { showNotification } = useNotification()

const date = props.startDate instanceof Date ? props.startDate : new Date(props.startDate)
const pad = (value: number) => String(value).padStart(2, '0')
const form = useForm(EditEventSchema, {
  title: props.title,
  description: props.description,
  startDate: date,
  startTime: `${pad(date.getHours())}:${pad(date.getMinutes())}`,
})

const { mutate, isPending } = useUpdateEvent()
const editEvent = () => {
  mutate(
    {
      id: props.eventId,
      data: {
        title: form.fields.value.title,
        description: form.fields.value.description,
        type: props.eventType,
        link: props.link,
        start_datetime: combineDateAndTime(
          form.fields.value.startDate,
          form.fields.value.startTime,
        ).toISOString(),
      },
    },
    {
      onError: (error) => {
        for (const [field, message] of Object.entries(error?.details || {})) {
          form.setError(field, message)
        }

        showNotification(error?.message, 'error')
      },
      onSuccess: () => {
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
.edit-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
</style>
