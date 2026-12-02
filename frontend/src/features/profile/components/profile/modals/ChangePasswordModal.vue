<template>
  <ui-modal v-model="isOpen" :close-on-backdrop="!passwordFormRef?.isSubmitting" max-width="620px">
    <template #title>
      <h2 class="modal-title">Change password</h2>
    </template>

    <password-change-form
      ref="passwordFormRef"
      :user-email="userEmail"
      @saved="close"
    />
  </ui-modal>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import UiModal from '@/components/ui/UiModal'
import { useGetUserProfile } from '@/api/accounts/accounts'
import PasswordChangeForm from './PasswordChangeForm.vue'

const isOpen = ref(false)
const passwordFormRef = ref<InstanceType<typeof PasswordChangeForm> | null>(null)
const { data: user } = useGetUserProfile()
const userEmail = computed(() => user.value?.email)

watch(isOpen, (open) => {
  if (!open) passwordFormRef.value?.reset()
})

function open() {
  isOpen.value = true
}

function close() {
  isOpen.value = false
}

defineExpose({ open, close })
</script>

<style scoped>
.modal-title {
  margin: 0;
  color: var(--foreground);
  font-family: var(--font-display);
  font-weight: 800;
}
</style>
