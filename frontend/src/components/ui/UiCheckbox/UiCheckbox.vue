<template>
  <CheckboxRoot
    v-bind="$attrs"
    :model-value="modelValue"
    :value="value"
    :disabled="disabled"
    :class="['ui-checkbox', { 'ui-checkbox-invalid': isInvalid }]"
    :aria-invalid="isInvalid || undefined"
    @update:model-value="handleModelUpdate"
  >
    <CheckboxIndicator class="ui-checkbox-indicator">
      <Check :size="14" aria-hidden="true" />
    </CheckboxIndicator>
  </CheckboxRoot>
</template>

<script setup lang="ts">
import { Check } from 'lucide-vue-next'
import { CheckboxIndicator, CheckboxRoot } from 'reka-ui'

defineOptions({ inheritAttrs: false })

withDefaults(
  defineProps<{
    modelValue?: boolean
    value?: string
    disabled?: boolean
    isInvalid?: boolean
  }>(),
  { modelValue: undefined, disabled: false, isInvalid: false },
)

const emit = defineEmits<{
  (event: 'update:modelValue', value: boolean): void
}>()

function handleModelUpdate(value: boolean | 'indeterminate') {
  emit('update:modelValue', value === true)
}
</script>

<style scoped>
.ui-checkbox {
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

.ui-checkbox[data-state='checked'] {
  border-color: var(--primary);
  background: var(--primary);
}

.ui-checkbox-invalid {
  border-color: var(--destructive);
}

.ui-checkbox:focus-visible {
  outline: 2px solid var(--ring);
  outline-offset: 2px;
}

.ui-checkbox:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.ui-checkbox-indicator {
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
</style>
