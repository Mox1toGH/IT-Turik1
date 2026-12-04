<template>
  <ui-modal v-model="isOpen" max-width="960px" @close="handleClose" scrollable>
    <template #title>
      <h2>Create round</h2>
    </template>

    <form id="round-form" class="round-form" novalidate @submit.prevent="handleSubmit">
      <div class="form-section">
        <div class="form-grid">
          <label class="form-item title-field">
            <div class="form-field-heading">
              <span class="form-label">Name</span>
              <small class="form-hint text-sm">Shown to teams and jurors.</small>
            </div>
            <ui-input
              v-model="form.fields.value.name"
              placeholder="Enter round title"
              :isInvalid="!!form.errors.value.name"
              @blur="form.validateField('name')"
            />
            <small v-if="form.errors.value.name" class="text-error">
              {{ form.errors.value.name }}
            </small>
          </label>

          <label class="form-item desc-field">
            <div class="form-field-heading">
              <span class="form-label">Description</span>
              <small class="form-hint text-sm">
                Explain the goal and instructions for this round.
              </small>
            </div>
            <editor-modal
              v-model="form.fields.value.description"
              title="Description"
              addText="Add description"
              editText="Edit description"
              ariaLabel="Description editor"
              @blur="form.validateField('description')"
            />
            <small v-if="form.errors.value.description" class="text-error">
              {{ form.errors.value.description }}
            </small>
          </label>
        </div>
      </div>

      <div class="form-section">
        <div class="schedule-grid">
          <label class="form-item">
            <div class="form-field-heading">
              <span class="form-label">Start date/time</span>
              <small v-if="!previousRound" class="form-hint text-sm">
                Choose when this round starts.
              </small>
              <small v-if="previousRound" class="form-hint text-sm">
                End date of “{{ previousRound.name || 'previous round' }}”.
              </small>
            </div>
            <div class="datetime-row">
              <ui-date-picker
                v-model="form.fields.value.start_date"
                :isInvalid="!!form.errors.value.start_date"
                @blur="form.validateField('start_date')"
              />

              <ui-input
                v-model="form.fields.value.start_time"
                type="time"
                :isInvalid="!!form.errors.value.start_time"
                @blur="form.validateField('start_time')"
              />
            </div>

            <small v-if="form.errors.value.start_date" class="text-error">
              {{ form.errors.value.start_date }}
            </small>
            <small v-if="form.errors.value.start_time" class="text-error">
              {{ form.errors.value.start_time }}
            </small>
          </label>

          <label class="form-item">
            <div class="form-field-heading">
              <span class="form-label">End date/time</span>
              <small class="form-hint text-sm">
                The date is one day after the start; choose the closing time.
              </small>
            </div>

            <div class="datetime-row">
              <ui-date-picker
                v-model="form.fields.value.end_date"
                :isInvalid="!!form.errors.value.end_date"
                @blur="form.validateField('end_date')"
              />

              <ui-input
                v-model="form.fields.value.end_time"
                type="time"
                :isInvalid="!!form.errors.value.end_time"
                @blur="form.validateField('end_time')"
              />
            </div>

            <small v-if="form.errors.value.end_date" class="text-error">
              {{ form.errors.value.end_date }}
            </small>
            <small v-if="form.errors.value.end_time" class="text-error">
              {{ form.errors.value.end_time }}
            </small>
          </label>
        </div>
      </div>

      <div class="form-section">
        <div class="requirements-grid">
          <label class="form-item">
            <div class="form-field-heading">
              <span class="form-label">Technical requirements</span>
              <small class="form-hint text-sm">
                List tools, platforms, or technical constraints.
              </small>
            </div>
            <editor-modal
              v-model="form.fields.value.tech_requirements"
              title="Technical requirements"
              addText="Add technical requirements"
              editText="Edit technical requirements"
              ariaLabel="Technical requirements editor"
              @blur="form.validateField('tech_requirements')"
            />
            <small v-if="form.errors.value.tech_requirements" class="text-error">
              {{ form.errors.value.tech_requirements }}
            </small>
          </label>

          <label class="form-item">
            <div class="form-field-heading">
              <span class="form-label">Must have</span>
              <small class="form-hint text-sm">List the required features or deliverables.</small>
            </div>
            <editor-modal
              v-model="form.fields.value.must_have_requirements"
              title="Must have"
              addText="Add must have"
              editText="Edit must have"
              ariaLabel="Must have editor"
              @blur="form.validateField('must_have_requirements')"
            />
            <small v-if="form.errors.value.must_have_requirements" class="text-error">
              {{ form.errors.value.must_have_requirements }}
            </small>
          </label>
        </div>
      </div>

      <div class="form-section">
        <div class="evaluation-grid">
          <label class="form-item passing-count-field">
            <div class="form-field-heading">
              <span class="form-label">Passing count</span>
              <small class="form-hint text-sm">
                Number of teams that advance from this round.
              </small>
            </div>
            <ui-number-input
              v-model="form.fields.value.passing_count"
              min="0"
              placeholder="Enter passing teams count"
              :isInvalid="!!form.errors.value.passing_count"
              @blur="form.validateField('passing_count')"
            />
            <small v-if="form.errors.value.passing_count" class="text-error">
              {{ form.errors.value.passing_count }}
            </small>
          </label>

          <label class="form-item criteria-field">
            <div class="form-field-heading">
              <span class="form-label">Evaluation criteria</span>
              <small class="form-hint text-sm">
                Add the criteria jurors will use to score submissions.
              </small>
            </div>
            <add-criteria-modal
              v-model="form.fields.value.criteria"
              @blur="form.validateField('criteria')"
            />
            <small v-if="form.errors.value.criteria" class="text-error">
              {{ form.errors.value.criteria }}
            </small>
          </label>
        </div>
      </div>
    </form>

    <template #footer>
      <ui-button variant="secondary" @click="isOpen = false">Cancel</ui-button>
      <ui-button type="submit" form="round-form" :disabled="isPending">
        <LoaderCircle class="animate-spin" v-if="isPending" />
        <span>Create round</span>
      </ui-button>
    </template>
  </ui-modal>
</template>

<script setup lang="ts">
import UiButton from '@/components/ui/UiButton'
import UiModal from '@/components/ui/UiModal'
import UiDatePicker from '@/components/ui/UiDatePicker'
import UiNumberInput from '@/components/ui/UiNumberInput'
import UiInput from '@/components/ui/UiInput'
import { LoaderCircle } from 'lucide-vue-next'
import AddCriteriaModal from './AddCriteriaModal.vue'
import EditorModal from '@/components/shared/EditorModal.vue'
import { useForm } from '@/composables/useForm'
import { CreateRoundSchema } from '@/schemas/tournaments.schema'
import type { JSONContent } from '@tiptap/core'
import { useNotification } from '@/composables/useNotification'
import { combineDateAndTime } from '@/lib/date'
import {
  getGetTournamentQueryKey,
  getListRoundsQueryKey,
  useCreateRound,
} from '@/api/tournaments/tournaments'
import type { TournamentResponse } from '@/api/backendAPINinja.schemas'
import { computed, watch } from 'vue'
import { useQueryClient } from '@tanstack/vue-query'

interface RoundCriteriaItem {
  id: string
  name: string
  description: string
  max_score: number
}

interface Form {
  name: string
  passing_count: number
  tech_requirements?: JSONContent
  description?: JSONContent
  must_have_requirements?: JSONContent
  criteria: RoundCriteriaItem[]
  start_date: Date
  start_time: string
  end_date: Date
  end_time: string
}

const props = defineProps<{
  tournamentId: number
  tournament: TournamentResponse
}>()

const isOpen = defineModel<boolean>({ required: true })

function getPreviousRound(tournament: TournamentResponse) {
  return [...tournament.rounds].sort(
    (a, b) => new Date(b.end_date).getTime() - new Date(a.end_date).getTime(),
  )[0]
}

function getInitialSchedule(tournament: TournamentResponse) {
  const previousRound = getPreviousRound(tournament)
  const previousRoundEnd = previousRound ? new Date(previousRound.end_date) : null
  const start = previousRoundEnd
    ? new Date(previousRoundEnd.getTime() + 60_000)
    : new Date(tournament.start_date)
  const end = new Date(start)
  end.setDate(end.getDate() + 1)
  end.setHours(23, 59, 0, 0)
  const formatTime = (date: Date) =>
    `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`

  return {
    start_date: previousRoundEnd ?? start,
    start_time: formatTime(start),
    end_date: end,
    end_time: formatTime(end),
  }
}

const previousRound = computed(() => getPreviousRound(props.tournament))

const { showNotification } = useNotification()
const queryClient = useQueryClient()

const form = useForm<Form>(CreateRoundSchema, {
  name: '',
  passing_count: 2,
  description: undefined,
  tech_requirements: undefined,
  must_have_requirements: undefined,
  criteria: [],
  ...getInitialSchedule(props.tournament),
})

watch(
  () => form.fields.value.start_date,
  (startDate) => {
    if (!startDate) return
    const endDate = new Date(startDate)
    endDate.setDate(endDate.getDate() + 1)
    form.fields.value.end_date = endDate
  },
)

let scheduleInitialized = false
watch([isOpen, () => props.tournament], ([open, tournament]) => {
  if (!open) {
    scheduleInitialized = false
    return
  }
  if (!tournament || scheduleInitialized) return

  Object.assign(form.fields.value, getInitialSchedule(tournament))
  scheduleInitialized = true
})

const { mutate: createRound, isPending } = useCreateRound()

function handleClose() {
  isOpen.value = false
}

function handleSubmit() {
  if (!form.validate()) return

  const { start_time, end_time, description, tech_requirements, must_have_requirements, ...rest } =
    form.fields.value

  createRound(
    {
      tournamentPk: props.tournamentId,
      data: {
        ...rest,
        description: description!,
        tech_requirements: tech_requirements!,
        must_have_requirements: must_have_requirements!,
        start_date: combineDateAndTime(form.fields.value.start_date, start_time).toISOString(),
        end_date: combineDateAndTime(form.fields.value.end_date, end_time).toISOString(),
      },
    },
    {
      onSuccess: () => {
        void queryClient.invalidateQueries({
          queryKey: getGetTournamentQueryKey(props.tournamentId),
        })
        void queryClient.invalidateQueries({
          queryKey: getListRoundsQueryKey(props.tournamentId),
        })
        isOpen.value = false
      },
      onError(error) {
        for (const [field, message] of Object.entries(error?.details || {})) {
          form.setError(field, message)
        }

        showNotification(error?.message, 'error')
      },
    },
  )
}
</script>

<style scoped>
.round-form {
  display: flex;
  flex-direction: column;
  padding-right: 0.25rem;
}

.form-section {
  padding: 1.5rem 0 2rem;
  border-bottom: 1px solid var(--line-soft);
}

.form-section:last-of-type {
  padding-bottom: 1rem;
  border-bottom: 0;
}

.form-grid,
.schedule-grid,
.requirements-grid,
.evaluation-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 1.2rem;
}

.form-item {
  min-width: 0;
}

.form-label {
  color: var(--foreground);
  font-size: var(--text-sm);
  line-height: var(--text-sm--line-height);
  font-weight: 700;
}

.datetime-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 140px;
  gap: 0.6rem;
  align-items: center;
}

.text-error {
  color: var(--destructive);
  font-size: var(--text-sm);
}

@media (max-width: 760px) {
  .form-grid,
  .schedule-grid,
  .requirements-grid,
  .evaluation-grid,
  .datetime-row {
    grid-template-columns: 1fr;
  }
}
</style>
