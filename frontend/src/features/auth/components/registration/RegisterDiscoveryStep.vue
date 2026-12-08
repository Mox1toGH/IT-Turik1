<template>
  <div class="choice-group" role="group" aria-labelledby="discovery-source-label">
    <div class="form-field-heading">
      <span id="discovery-source-label" class="form-label">Where did you hear about us?</span>
      <small class="form-hint">
        Your answer helps us understand how people find Star for Life Ukraine.
      </small>
    </div>
    <CheckboxGroupRoot
      v-model="form.fields.value.discovery_source"
      class="choice-list"
      role="group"
      aria-label="Referral sources"
    >
      <div v-for="source in DiscoverySourceOptions" :key="source" class="choice-option">
        <CheckboxRoot :value="source" :aria-label="source" class="checkbox-control">
          <CheckboxIndicator class="checkbox-indicator">
            <Check :size="14" aria-hidden="true" />
          </CheckboxIndicator>
        </CheckboxRoot>
        <span>{{ source }}</span>
      </div>
    </CheckboxGroupRoot>
    <small v-if="form.errors.value.discovery_source" class="text-error">{{
      form.errors.value.discovery_source
    }}</small>
  </div>
</template>

<script setup lang="ts">
import { Check } from 'lucide-vue-next'
import { CheckboxGroupRoot, CheckboxIndicator, CheckboxRoot } from 'reka-ui'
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

.checkbox-control {
  display: inline-flex;
  flex: 0 0 1.1rem;
  align-items: center;
  justify-content: center;
  width: 1.1rem;
  height: 1.1rem;
  margin-top: 0.1rem;
  padding: 0;
  border: 1px solid var(--border-strong);
  border-radius: 4px;
  background: var(--input);
  color: var(--primary-foreground);
  cursor: pointer;
}

.checkbox-control[data-state='checked'] {
  border-color: var(--primary);
  background: var(--primary);
}

.checkbox-control:focus-visible {
  outline: 2px solid var(--ring);
  outline-offset: 2px;
}

.checkbox-indicator {
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
</style>
