<template>
  <RadioGroupRoot
    v-model="model"
    class="ui-radio-list"
    :name="name"
    :required="required"
    :aria-label="ariaLabel"
    :aria-invalid="isInvalid || undefined"
    :class="{ 'ui-radio-list-invalid': isInvalid }"
  >
    <label v-for="option in options" :key="option.value" class="ui-radio-option">
      <RadioGroupItem
        :value="option.value"
        :aria-label="option.label"
        :aria-invalid="isInvalid || undefined"
        :class="{ 'ui-radio-control-invalid': isInvalid }"
        class="ui-radio-control"
      >
        <RadioGroupIndicator class="ui-radio-indicator" />
      </RadioGroupItem>
      <span>{{ option.label }}</span>
    </label>
  </RadioGroupRoot>
</template>

<script setup lang="ts">
import { RadioGroupIndicator, RadioGroupItem, RadioGroupRoot } from 'reka-ui'

interface RadioOption {
  value: string
  label: string
}

withDefaults(
  defineProps<{
    options: RadioOption[]
    name?: string
    ariaLabel?: string
    required?: boolean
    isInvalid?: boolean
  }>(),
  { required: false, isInvalid: false },
)

const model = defineModel<string>({ default: '' })
</script>

<style scoped>
.ui-radio-list {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
}

.ui-radio-option {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  color: var(--foreground);
  cursor: pointer;
}

.ui-radio-control {
  display: inline-flex;
  flex: 0 0 1.1rem;
  align-items: center;
  justify-content: center;
  width: 1.1rem;
  height: 1.1rem;
  margin-top: 0.1rem;
  padding: 0;
  border: 1px solid var(--border-strong);
  border-radius: 50%;
  background: var(--input);
  cursor: pointer;
}

.ui-radio-control[data-state='checked'] {
  border-color: var(--primary);
}

.ui-radio-control-invalid {
  border-color: var(--destructive);
}

.ui-radio-control:focus-visible {
  outline: 2px solid var(--ring);
  outline-offset: 2px;
}

.ui-radio-indicator {
  width: 0.55rem;
  height: 0.55rem;
  border-radius: 50%;
  background: var(--primary);
}
</style>
