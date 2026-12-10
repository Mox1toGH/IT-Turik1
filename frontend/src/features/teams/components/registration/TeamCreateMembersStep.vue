<template>
  <div class="form-item members-step">
    <user-picker
      v-model="form.fields.value.member_ids"
      :users="users"
      label="Initial members"
      selected-label="Selected members"
      empty-message="No other users are available to add."
      :is-loading="isLoading"
      :is-error="isError"
    />
    <small class="team-field-error text-error" role="alert">{{
      form.errors.value.member_ids
    }}</small>
  </div>
</template>

<script setup lang="ts">
import UserPicker from '@/components/shared/UserPicker.vue'
import type { useTeamCreateForm } from '../../composables/useTeamCreateForm'
import type { PagedTeamUserListResponseOrPublicUserResponseItemsItem } from '@/api/backendAPINinja.schemas'

type TeamCreateForm = ReturnType<typeof useTeamCreateForm>['form']
defineModel<TeamCreateForm>('form', { required: true })
defineProps<{
  users: PagedTeamUserListResponseOrPublicUserResponseItemsItem[]
  isLoading: boolean
  isError: boolean
}>()
</script>

<style scoped>
.team-field-error {
  display: block;
  min-height: 1.25rem;
}
.members-step {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
</style>
