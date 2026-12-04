<template>
  <input
    v-bind="$attrs"
    type="tel"
    inputmode="tel"
    autocomplete="tel"
    maxlength="18"
    :value="displayValue"
    :placeholder="placeholder"
    :class="['phone-input', { invalid: isInvalid }]"
    @input="handleInput"
  />
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  modelValue?: string
  placeholder?: string
  isInvalid?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  modelValue: '',
  placeholder: '+380 00 000 00 00',
  isInvalid: false,
})

const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

function nationalDigits(value: string): string | null {
  let digits = value.replace(/\D/g, '')
  if (digits.startsWith('380')) digits = digits.slice(3)
  else if (digits.startsWith('0')) digits = digits.slice(1)
  else if (digits.length && value.trim().startsWith('+')) return null
  return digits.slice(0, 9)
}

function formatPhone(digits: string): string {
  const parts = [digits.slice(0, 2), digits.slice(2, 5), digits.slice(5, 7), digits.slice(7, 9)]
  return `+380 ${parts.filter(Boolean).join(' ')}`
}

const displayValue = computed(() => {
  const digits = nationalDigits(props.modelValue)
  return digits === null ? props.modelValue : formatPhone(digits)
})

function caretForDigitCount(formatted: string, digitCount: number): number {
  if (digitCount <= 0) return 5
  let seen = 0
  for (let index = 5; index < formatted.length; index += 1) {
    if (/\d/.test(formatted[index] ?? '')) seen += 1
    if (seen >= digitCount) return index + 1
  }
  return formatted.length
}

function handleInput(event: Event) {
  const input = event.target as HTMLInputElement
  const rawValue = input.value
  const rawDigits = rawValue.replace(/\D/g, '')
  const prefixLength = rawDigits.startsWith('380') ? 3 : rawDigits.startsWith('0') ? 1 : 0
  const digitsBeforeCaret = rawValue.slice(0, input.selectionStart ?? rawValue.length).replace(/\D/g, '')
  const subscriberDigitsBeforeCaret = Math.max(0, digitsBeforeCaret.length - prefixLength)
  const digits = nationalDigits(rawValue) ?? ''
  const formatted = formatPhone(digits)

  // Update the DOM immediately so rejected letters and extra digits never linger visually.
  input.value = formatted
  const caret = caretForDigitCount(formatted, Math.min(subscriberDigitsBeforeCaret, digits.length))
  input.setSelectionRange(caret, caret)
  emit('update:modelValue', digits ? `+380${digits}` : '')
}
</script>

<style scoped>
.phone-input {
  width: 100%;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0.45rem 0.7rem;
  font: inherit;
  font-size: 0.84rem;
  background: var(--input);
  color: var(--foreground);
  transition:
    border-color 0.2s ease,
    box-shadow 0.2s ease;
}

.phone-input:focus {
  outline: none;
  border-color: transparent;
  box-shadow: inset 0 0 0 2px var(--ring);
}

.phone-input:disabled {
  cursor: not-allowed;
}

.phone-input.invalid {
  border-color: var(--destructive);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--destructive) 12%, transparent);
}
</style>
