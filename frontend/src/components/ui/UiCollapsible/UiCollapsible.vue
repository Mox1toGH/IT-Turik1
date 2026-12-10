<template>
  <CollapsibleRoot
    v-model:open="open"
    :disabled="disabled"
    class="ui-collapsible"
    :class="{ 'ui-collapsible--disabled': disabled }"
  >
    <CollapsibleTrigger class="ui-collapsible__trigger">
      <slot name="trigger" :open="open">
        <span>{{ triggerLabel }}</span>
      </slot>
      <ChevronDown class="ui-collapsible__chevron" :size="18" aria-hidden="true" />
    </CollapsibleTrigger>

    <CollapsibleContent class="ui-collapsible__content">
      <div class="ui-collapsible__content-inner">
        <slot :open="open" />
      </div>
    </CollapsibleContent>
  </CollapsibleRoot>
</template>

<script setup lang="ts">
import { ChevronDown } from 'lucide-vue-next'
import { CollapsibleContent, CollapsibleRoot, CollapsibleTrigger } from 'reka-ui'

withDefaults(
  defineProps<{
    disabled?: boolean
    triggerLabel?: string
  }>(),
  {
    disabled: false,
    triggerLabel: 'Show details',
  },
)

const open = defineModel<boolean>('open', { default: false })
</script>

<style scoped>
.ui-collapsible {
  min-width: 0;
  overflow: hidden;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--card);
}

.ui-collapsible__trigger {
  display: flex;
  width: 100%;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.85rem 1rem;
  border: 0;
  background: transparent;
  color: inherit;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.ui-collapsible__trigger:hover:not(:disabled) {
  background: var(--subtle);
}

.ui-collapsible__trigger:focus-visible {
  outline: 2px solid var(--ring);
  outline-offset: -2px;
}

.ui-collapsible__chevron {
  flex: 0 0 auto;
  color: var(--muted-foreground);
  transition: transform 160ms ease;
}

.ui-collapsible__trigger[data-state='open'] .ui-collapsible__chevron {
  transform: rotate(180deg);
}

.ui-collapsible--disabled .ui-collapsible__trigger {
  cursor: not-allowed;
  opacity: 0.55;
}

.ui-collapsible__content-inner {
  padding: 0.5rem 1rem 1rem;
}

.ui-collapsible__content[data-state='open'] {
  animation: ui-collapsible-open 180ms ease-out;
}

.ui-collapsible__content[data-state='closed'] {
  animation: ui-collapsible-close 150ms ease-in;
}

@keyframes ui-collapsible-open {
  from {
    height: 0;
    opacity: 0;
  }

  to {
    height: var(--reka-collapsible-content-height);
    opacity: 1;
  }
}

@keyframes ui-collapsible-close {
  from {
    height: var(--reka-collapsible-content-height);
    opacity: 1;
  }

  to {
    height: 0;
    opacity: 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  .ui-collapsible__chevron,
  .ui-collapsible__content {
    transition: none;
    animation: none;
  }
}
</style>
