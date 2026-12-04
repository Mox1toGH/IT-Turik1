<template>
  <ui-modal v-model="isOpen" :close-on-backdrop="canCloseOnBackdrop" max-width="620px" scrollable>
    <template #title>
      <div class="modal-title">
        <p class="section-eyebrow">Account</p>
        <h2>Edit profile</h2>
      </div>
    </template>

    <profile-details-form ref="profileFormRef" @saved="closeAfterSave" @cancel="close" />
  </ui-modal>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import UiModal from '@/components/ui/UiModal'
import ProfileDetailsForm from './ProfileDetailsForm.vue'

const props = withDefaults(
  defineProps<{
    defaultOpen?: boolean
  }>(),
  { defaultOpen: false },
)

const isOpen = ref(props.defaultOpen)
const profileFormRef = ref<InstanceType<typeof ProfileDetailsForm> | null>(null)

const canCloseOnBackdrop = computed(() => !profileFormRef.value?.isSubmitting)

const open = () => {
  isOpen.value = true
}

const close = () => {
  if (!canCloseOnBackdrop.value) return
  isOpen.value = false
}

const closeAfterSave = () => {
  isOpen.value = false
}

defineExpose({ open, close })
</script>

<style scoped>
.modal-title h2 {
  margin: 0.2rem 0 0;
  color: var(--foreground);
  font-family: var(--font-display);
  font-weight: 800;
}
</style>
