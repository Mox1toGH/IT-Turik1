<template>
  <ui-popover v-model="isOpen" min-width="150px" header="Team actions">
    <template #trigger>
      <ui-button variant="secondary" size="sm" aria-label="Team actions">
        <MoreHorizontal :size="18" />
      </ui-button>
    </template>
    <template #default="{ close }">
      <div class="actions-list">
        <ui-button variant="secondary" size="sm" @click="rename(close)">Rename</ui-button>
        <ui-button
          variant="danger"
          size="sm"
          :disabled="team.is_in_active_tournament"
          @click="remove(close)"
        >
          Delete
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
import type { AdminTeamListItemResponse } from '@/api/backendAPINinja.schemas'

const props = defineProps<{ team: AdminTeamListItemResponse }>()
const emit = defineEmits<{
  rename: [team: AdminTeamListItemResponse]
  remove: [team: AdminTeamListItemResponse]
}>()
const isOpen = ref(false)

function rename(close: () => void) {
  close()
  emit('rename', props.team)
}

function remove(close: () => void) {
  close()
  emit('remove', props.team)
}
</script>

<style scoped>
.actions-list {
  display: grid;
  gap: 0.35rem;
}
</style>
