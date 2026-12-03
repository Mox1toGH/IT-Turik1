<template>
  <ui-popover v-if="!disabled" v-model="isOpen" min-width="160px" header="User actions">
    <template #trigger>
      <ui-button variant="secondary" size="sm" aria-label="User actions">
        <MoreHorizontal :size="18" />
      </ui-button>
    </template>
    <template #default="{ close }">
      <div class="actions-list">
        <ui-button variant="secondary" size="sm" @click="edit(close)">Change role</ui-button>
        <ui-button
          :variant="user.is_active ? 'danger' : 'secondary'"
          size="sm"
          @click="toggle(close)"
        >
          {{ user.is_active ? 'Deactivate' : 'Activate' }}
        </ui-button>
      </div>
    </template>
  </ui-popover>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { MoreHorizontal } from 'lucide-vue-next'
import UiButton from '@/components/ui/UiButton'
import UiPopover from '@/components/ui/UiPopover'
import type { ModeratedUser } from '../api/moderation'

const props = defineProps<{ user: ModeratedUser; disabled?: boolean }>()
const emit = defineEmits<{
  edit: [user: ModeratedUser]
  toggle: [user: ModeratedUser]
}>()
const isOpen = ref(false)

function edit(close: () => void) {
  close()
  emit('edit', props.user)
}

function toggle(close: () => void) {
  close()
  emit('toggle', props.user)
}
</script>

<style scoped>
.actions-list {
  display: grid;
  gap: 0.35rem;
}
</style>
