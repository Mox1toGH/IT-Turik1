<template>
  <div class="choice-group" role="group" aria-labelledby="discovery-source-label">
    <div class="form-field-heading">
      <span id="discovery-source-label" class="form-label">Where did you hear about us?</span>
      <small class="form-hint">
        Your answer helps us understand how people find Star for Life Ukraine.
      </small>
    </div>
    <ui-checkbox-group
      v-model="form.fields.value.discovery_source"
      class="choice-list"
      aria-label="Referral sources"
    >
      <div v-for="source in DiscoverySourceOptions" :key="source" class="choice-option">
        <ui-checkbox :value="source" :aria-label="source" />
        <span>{{ source }}</span>
      </div>
    </ui-checkbox-group>
    <small v-if="form.errors.value.discovery_source" class="text-error">{{
      form.errors.value.discovery_source
    }}</small>
  </div>
</template>

<script setup lang="ts">
import UiCheckbox from '@/components/ui/UiCheckbox'
import UiCheckboxGroup from '@/components/ui/UiCheckboxGroup'
import type { UseFormReturn } from '@/composables/useForm'
import { DiscoverySourceOptions } from '@/schemas/auth.schema'
import type { RegisterFormValues } from '../../types'

const form = defineModel<UseFormReturn<RegisterFormValues>>('form', { required: true })
</script>

<style scoped>
.form-hint {
  margin: 0;
}

.choice-group {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.choice-list {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
}

.choice-option {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  color: var(--foreground);
}

</style>
