<template>
  <management-action-card
    title="Password and security"
    description="Change your password here, or send a reset email if you cannot access your current password."
  >
    <template #action>
      <ui-button type="button" @click="changePasswordModal?.open()">Change password</ui-button>
    </template>
  </management-action-card>

  <change-password-modal ref="changePasswordModal" />
</template>

<script setup lang="ts">
import { ref } from 'vue'
import UiButton from '@/components/ui/UiButton'
import ManagementActionCard from '@/components/shared/ManagementActionCard.vue'
import ChangePasswordModal from '../modals/ChangePasswordModal.vue'

const changePasswordModal = ref<InstanceType<typeof ChangePasswordModal> | null>(null)
</script>
