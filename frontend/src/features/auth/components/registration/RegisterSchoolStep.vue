<template>
  <div class="register-fields">
    <div class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Область</span>
        <small class="form-hint">Оберіть область зі списку.</small>
      </div>
      <ui-button type="button" variant="secondary" @click="isRegionModalOpen = true">
        Обрати область
      </ui-button>
      <small v-if="form.fields.value.region" class="selected-regions">
        {{ form.fields.value.region }}
      </small>
      <small v-if="form.errors.value.region" class="text-error">{{
        form.errors.value.region
      }}</small>
    </div>

    <ui-modal v-model="isRegionModalOpen" max-width="760px" scrollable>
      <template #title>Оберіть область</template>
      <ui-input
        v-model="regionSearch"
        class="region-search"
        type="search"
        placeholder="Пошук області"
        aria-label="Пошук області"
        autocomplete="off"
      />
      <div class="region-grid" role="group" aria-label="Область">
        <label v-for="region in filteredRegions" :key="region" class="region-option">
          <ui-checkbox
            :model-value="form.fields.value.region === region"
            :aria-label="region"
            @update:model-value="setRegion(region, $event)"
          />
          <span>{{ region }}</span>
        </label>
      </div>
      <ui-empty-card
        v-if="!filteredRegions.length"
        message="Області за таким запитом не знайдено."
      />
      <template #footer>
        <ui-button @click="isRegionModalOpen = false">Готово</ui-button>
      </template>
    </ui-modal>

    <div class="form-item choice-list" role="group" aria-label="Місце проживання">
      <label class="choice-option">
        <ui-checkbox
          :model-value="form.fields.value.region === ResidenceOptions.displaced"
          aria-label="Тимчасово перебуваю не за основним місцем проживання (ВПО)"
          @update:model-value="setRegion(ResidenceOptions.displaced, $event)"
        />
        <span>Тимчасово перебуваю не за основним місцем проживання (ВПО)</span>
      </label>
      <label class="choice-option">
        <ui-checkbox
          :model-value="form.fields.value.region === ResidenceOptions.abroad"
          aria-label="Проживаю за кордоном"
          @update:model-value="setRegion(ResidenceOptions.abroad, $event)"
        />
        <span>Проживаю за кордоном</span>
      </label>
    </div>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Full school name</span>
        <small class="form-hint"
          >Enter your school’s complete official name without abbreviations.</small
        >
      </div>
      <ui-input
        v-model="form.fields.value.school_name"
        autocomplete="organization"
        placeholder="Full official school name"
        required
        :is-invalid="!!form.errors.value.school_name"
        @blur="form.validateField('school_name')"
      />
      <small v-if="form.errors.value.school_name" class="text-error">{{
        form.errors.value.school_name
      }}</small>
    </label>
  </div>
</template>

<script setup lang="ts">
import UiInput from '@/components/ui/UiInput'
import UiButton from '@/components/ui/UiButton'
import UiModal from '@/components/ui/UiModal'
import UiCheckbox from '@/components/ui/UiCheckbox'
import type { UseFormReturn } from '@/composables/useForm'
import { RegionOptions, ResidenceOptions } from '@/schemas/auth.schema'
import type { RegisterFormValues } from '../../types'
import { computed, ref, watch } from 'vue'
import UiEmptyCard from '@/components/ui/UiEmptyCard/UiEmptyCard.vue'

const form = defineModel<UseFormReturn<RegisterFormValues>>('form', { required: true })
const isRegionModalOpen = ref(false)
const regionSearch = ref('')
const filteredRegions = computed(() => {
  const query = regionSearch.value.trim().toLocaleLowerCase('uk')
  return RegionOptions.filter((region) => region.toLocaleLowerCase('uk').includes(query))
})

function setRegion(region: string, checked: boolean) {
  if (checked === true) form.value.fields.value.region = region
  else if (form.value.fields.value.region === region) form.value.fields.value.region = ''
  form.value.validateField('region')
}

watch(isRegionModalOpen, (isOpen) => {
  if (!isOpen) regionSearch.value = ''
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
.selected-regions {
  color: var(--muted-foreground);
}
.region-search {
  width: 100%;
  margin-bottom: 0.8rem;
}
.region-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 13rem), 1fr));
  gap: 0.6rem;
  margin-top: 0.75rem;
}
.region-option {
  display: flex;
  align-items: flex-start;
  gap: 0.55rem;
  min-width: 0;
  padding: 0.6rem 0.7rem;
  border: 1px solid var(--border);
  border-radius: 8px;
  color: var(--foreground);
  cursor: pointer;
}
.region-option span {
  min-width: 0;
  overflow-wrap: anywhere;
}
.choice-list {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.75rem;
}

.choice-option {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  color: var(--foreground);
}
</style>
