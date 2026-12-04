<template>
  <ui-button variant="secondary" type="button" @click="openModal">
    {{ criteriaCount > 0 ? `Edit criteria (${criteriaCount})` : 'Add criteria' }}
  </ui-button>

  <ui-modal v-model="isOpen" :maxWidth="'760px'" @close="closeModal">
    <template #title>
      <h2>Add criteria</h2>
    </template>

    <div class="criteria-panel">
      <div class="add-criteria">
        <div class="add-criteria-header">
          <h3>New criterion</h3>
          <p class="hint">Add one criterion at a time to keep scoring simple.</p>
        </div>

        <div class="add-criteria-grid">
          <label class="form-item">
            <span class="field-label">Name</span>
            <ui-input v-model="newCriterion.name" placeholder="Backend quality" />
          </label>

          <label class="form-item">
            <span class="field-label">Max score</span>
            <ui-number-input v-model.number="newCriterion.max_score" min="1" placeholder="10" />
          </label>

          <label class="form-item full-width">
            <span class="field-label">Description</span>
            <ui-text-area
              :model-value="newCriterion.description"
              :is-invalid="!!descriptionError"
              placeholder="Short description of what judges should assess"
              required
              @update:model-value="handleDescriptionInput"
            />
            <small v-if="descriptionError" class="description-error" role="alert">
              {{ descriptionError }}
            </small>
          </label>
        </div>

        <div class="button-row">
          <ui-button type="button" @click="addCriterion">Add criterion</ui-button>
        </div>
      </div>

      <ui-empty-card v-if="criteriaCount === 0" message="No criteria added yet." />

      <div v-else class="criteria-list">
        <div v-for="criterion in criteriaList" :key="criterion.id" class="criteria-card">
          <div class="criteria-card-info">
            <div class="criteria-card-title">
              <h3 :title="criterion.name">{{ truncateText(criterion.name, 100) }}</h3>
              <span class="criteria-score">Max {{ criterion.max_score }}</span>
            </div>
            <p class="criteria-description">{{ criterion.description }}</p>
          </div>

          <div class="criteria-card-actions">
            <ui-button
              variant="secondary"
              class="delete-button"
              type="button"
              @click="removeCriterion(criterion.id)"
            >
              Delete
            </ui-button>
          </div>
        </div>
      </div>
    </div>
  </ui-modal>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import UiButton from '@/components/ui/UiButton'
import UiInput from '@/components/ui/UiInput'
import UiNumberInput from '@/components/ui/UiNumberInput'
import UiModal from '@/components/ui/UiModal'
import UiEmptyCard from '@/components/ui/UiEmptyCard'
import UiTextArea from '@/components/ui/UiTextArea'
import { truncateText } from '@/lib/utils'
import type { Criterion } from '@/features/tournaments/types'

const emit = defineEmits<{
  (e: 'blur'): void
}>()

const modelValue = defineModel<Criterion[]>({ default: () => [] })

const isOpen = ref(false)
const descriptionError = ref('')
const criteriaList = computed(() => modelValue.value ?? [])
const criteriaCount = computed(() => criteriaList.value.length)

const newCriterion = ref<Omit<Criterion, 'id'>>({
  name: '',
  description: '',
  max_score: 1,
})

function openModal() {
  descriptionError.value = ''
  isOpen.value = true
}

function closeModal() {
  isOpen.value = false
  emit('blur')
}

function addCriterion() {
  const name = newCriterion.value.name.trim()
  const description = newCriterion.value.description.trim()
  const maxScore = Number(newCriterion.value.max_score)

  if (!description) {
    descriptionError.value = 'Criterion description is required.'
    return
  }
  if (!name || maxScore < 1) return

  modelValue.value = [
    ...criteriaList.value,
    {
      id: crypto.randomUUID(),
      name,
      description,
      max_score: maxScore,
    },
  ]

  newCriterion.value = { name: '', description: '', max_score: 1 }
  descriptionError.value = ''
  emit('blur')
}

function handleDescriptionInput(value: string) {
  newCriterion.value.description = value
  if (value.trim()) descriptionError.value = ''
}

function removeCriterion(id: string) {
  modelValue.value = criteriaList.value.filter((criterion) => criterion.id !== id)
  emit('blur')
}
</script>

<style scoped>
.criteria-panel {
  display: grid;
  gap: 1.25rem;
}

.criteria-list {
  display: grid;
  gap: 0;
  overflow-y: auto;
  max-height: 200px;
}

.criteria-card {
  display: grid;
  gap: 0.75rem;
  padding: 0.9rem 0;
  border-top: 1px solid var(--border);
}

.criteria-card-info {
  display: grid;
  gap: 0.45rem;
}

.criteria-card-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}

.criteria-card-title h3 {
  font-size: 1rem;
}

.criteria-score {
  color: var(--muted-foreground);
  font-size: 0.92rem;
  white-space: nowrap;
}

.criteria-description {
  margin: 0;
  color: var(--foreground);
  font-family: var(--font-body);
  line-height: 1.6;
  font-size: 0.95rem;
  overflow-x: auto;
  overflow-wrap: break-word;
  max-width: 100%;
  white-space: pre-wrap;
}

.criteria-card-actions {
  display: flex;
  justify-content: flex-end;
  align-items: flex-start;
}

.delete-button {
  padding: 0.55rem 0.85rem;
}

.add-criteria {
  display: grid;
  gap: 1rem;
  padding-bottom: 1.25rem;
  border-bottom: 1px solid var(--border);
}

.add-criteria-header {
  display: grid;
  gap: 0.35rem;
}

.add-criteria-header h3 {
  font-size: 1rem;
}

.hint {
  color: var(--muted-foreground);
  font-size: 0.9rem;
  line-height: 1.5;
}

.description-error {
  color: var(--destructive);
  font-size: 0.82rem;
}

.add-criteria-grid {
  display: grid;
  gap: 1rem;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
}

.field-label {
  color: var(--muted-foreground);
  font-size: 0.82rem;
  font-weight: 600;
}

.full-width {
  grid-column: 1 / -1;
}

.button-row {
  display: flex;
  justify-content: flex-end;
}

ui-input,
ui-button {
  width: 100%;
}

@media (max-width: 780px) {
  .criteria-card {
    grid-template-columns: 1fr;
  }

  .criteria-card-actions {
    justify-content: flex-start;
  }

  .add-criteria-grid {
    grid-template-columns: 1fr;
  }
}
</style>
