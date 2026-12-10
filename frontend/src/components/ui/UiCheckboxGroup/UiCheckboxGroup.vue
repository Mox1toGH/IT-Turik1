<template>
  <CheckboxGroupRoot
    v-model="model"
    v-bind="$attrs"
    :aria-label="ariaLabel"
    :required="required"
    :disabled="disabled"
  >
    <slot />
  </CheckboxGroupRoot>
</template>

<script setup lang="ts">
import { CheckboxGroupRoot } from 'reka-ui'

defineOptions({ inheritAttrs: false })

withDefaults(
  defineProps<{
    ariaLabel?: string
    required?: boolean
    disabled?: boolean
  }>(),
  { required: false, disabled: false },
)

const model = defineModel<string[]>({ default: () => [] })
</script>
