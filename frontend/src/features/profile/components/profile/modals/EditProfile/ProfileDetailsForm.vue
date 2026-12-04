<template>
  <form class="profile-form" novalidate @submit.prevent="handleSubmit">
    <div class="form-panel">
      <ui-query-block :query="userQuery">
        <div class="row two">
          <label class="field">
            <span class="label">Full name</span>
            <ui-query-field>
              <template #skeleton
                ><ui-skeleton variant="rect" width="100%" height="40px"
              /></template>
              <ui-input
                v-model="form.fields.value.full_name"
                :disabled="isFormDisabled"
                :isInvalid="!!form.errors.value.full_name"
                style="width: 100%"
                type="text"
                placeholder="John Doe"
                required
                @blur="form.validateField('full_name')"
              />
            </ui-query-field>
            <small v-if="form.errors.value.full_name" class="error">{{
              form.errors.value.full_name
            }}</small>
          </label>

          <label class="field">
            <span class="label">Username</span>
            <ui-query-field>
              <template #skeleton
                ><ui-skeleton variant="rect" width="100%" height="40px"
              /></template>
              <ui-input
                v-model="form.fields.value.username"
                :disabled="isFormDisabled"
                readonly
                aria-readonly="true"
                :isInvalid="!!form.errors.value.username"
                style="width: 100%"
                placeholder="johndoe"
              />
            </ui-query-field>
            <small class="hint">Username cannot be changed.</small>
            <small v-if="form.errors.value.username" class="error">{{
              form.errors.value.username
            }}</small>
          </label>

          <label class="field">
            <span class="label">Phone number</span>
            <ui-query-field>
              <template #skeleton
                ><ui-skeleton variant="rect" width="100%" height="40px"
              /></template>
              <PhoneField
                v-model="form.fields.value.phone"
                :disabled="isFormDisabled"
                :isInvalid="!!form.errors.value.phone"
                @blur="form.validateField('phone')"
              />
            </ui-query-field>
            <small class="hint">Ukrainian number, e.g. +380 50 123 45 67</small>
            <small v-if="form.errors.value.phone" class="error">{{
              form.errors.value.phone
            }}</small>
          </label>

          <label class="field">
            <span class="label">City</span>
            <ui-query-field>
              <template #skeleton
                ><ui-skeleton variant="rect" width="100%" height="40px"
              /></template>
              <ui-input
                v-model="form.fields.value.city"
                :disabled="isFormDisabled"
                :isInvalid="!!form.errors.value.city"
                style="width: 100%"
                type="text"
                placeholder="Kyiv"
                required
                @blur="form.validateField('city')"
              />
            </ui-query-field>
            <small v-if="form.errors.value.city" class="error">{{ form.errors.value.city }}</small>
          </label>
        </div>
      </ui-query-block>
    </div>

    <div class="footer-actions">
      <ui-button
        type="button"
        variant="secondary"
        :disabled="isUpdatingProfile || isFormDisabled"
        @click="emit('cancel')"
      >
        Cancel
      </ui-button>
      <ui-button type="submit" :disabled="isUpdatingProfile || isFormDisabled">
        <LoaderCircle class="animate-spin" v-if="isUpdatingProfile" />
        Save changes
      </ui-button>
    </div>
  </form>
</template>

<script setup lang="ts">
import { computed, watch } from 'vue'
import PhoneField from '@/components/shared/PhoneField.vue'
import UiButton from '@/components/ui/UiButton'
import UiInput from '@/components/ui/UiInput'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { LoaderCircle } from 'lucide-vue-next'
import { useForm } from '@/composables/useForm'
import { useNotification } from '@/composables/useNotification'
import { EditProfileSchema } from '@/schemas/profile.schema'
import { useGetUserProfile, useUpdateUserProfile } from '@/api/accounts/accounts'

interface ProfileForm {
  username: string
  full_name: string
  phone: string
  city: string
}

const emit = defineEmits<{
  cancel: []
  saved: []
}>()

const { showNotification } = useNotification()
const userQuery = useGetUserProfile()
const { data: user } = userQuery

// The form stays disabled until the profile request settles (successfully or
// not), so the user never edits stale values.
const isFormDisabled = computed(() => userQuery.isPending.value || userQuery.isError.value)

const form = useForm<ProfileForm>(EditProfileSchema, {
  username: '',
  full_name: '',
  phone: '',
  city: '',
})

const { mutate: updateProfile, isPending: isUpdatingProfile } = useUpdateUserProfile()

const handleSubmit = () => {
  if (!form.validate()) return

  updateProfile(
    { data: form.fields.value },
    {
      onSuccess: () => {
        showNotification('Profile updated successfully.', 'success')
        emit('saved')
      },
      onError: (error) => {
        for (const [field, message] of Object.entries(error?.details || {})) {
          form.setError(field, message)
        }
        showNotification(error?.message, 'error')
      },
    },
  )
}

watch(
  user,
  (u) => {
    if (!u) return
    form.hydrate({
      username: u.username ?? '',
      full_name: u.full_name ?? '',
      phone: u.phone ?? '',
      city: u.city ?? '',
    })
  },
  { immediate: true },
)

defineExpose({ isSubmitting: isUpdatingProfile })
</script>

<style scoped>
.profile-form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.form-panel {
  display: grid;
  gap: 14px;
}

.row.two {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.field {
  display: grid;
  gap: 6px;
}

.field :deep(input) {
  box-sizing: border-box;
  height: 36px;
}

.label {
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--muted-foreground);
}

.error {
  color: var(--destructive);
  font-size: 0.8rem;
}

.hint {
  color: var(--muted-foreground);
  font-size: 0.8rem;
}

.footer-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  flex-wrap: wrap;
}

@media (max-width: 760px) {
  .row.two {
    grid-template-columns: 1fr;
  }

  .footer-actions {
    flex-direction: column;
  }

  .footer-actions .btn {
    width: 100%;
  }
}
</style>
