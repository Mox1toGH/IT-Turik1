<template>
  <div class="register-fields">
    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Role</span>
        <small class="form-hint">Choose the role you’ll use on the platform.</small>
      </div>
      <ui-select
        v-model="form.fields.value.role"
        :options="roleOptions"
        class="select-control"
        @blur="form.validateField('role')"
      />
      <small v-if="form.errors.value.role" class="text-error">{{ form.errors.value.role }}</small>
    </label>

    <label v-if="isRestrictedRole" class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Activation code</span>
        <small class="form-hint">
          A valid code is needed to register as an organizer, jury member, or admin.
        </small>
      </div>
      <ui-input
        v-model="form.fields.value.activation_code"
        placeholder="Enter your activation code"
        required
        :is-invalid="!!form.errors.value.activation_code"
        @blur="form.validateField('activation_code')"
      />
      <small v-if="form.errors.value.activation_code" class="text-error">{{
        form.errors.value.activation_code
      }}</small>
    </label>
  </div>
</template>

<script setup lang="ts">
import { computed, watch } from 'vue'
import UiInput from '@/components/ui/UiInput'
import UiSelect from '@/components/ui/UiSelect'
import type { UseFormReturn } from '@/composables/useForm'
import type { UserRole } from '@/shared/types/user'
import type { RegisterFormValues } from '../../types'

const form = defineModel<UseFormReturn<RegisterFormValues>>('form', { required: true })
const restrictedRoles: UserRole[] = ['jury', 'organizer', 'admin']
const roleOptions = [
  { value: 'team', label: 'Team Member' },
  { value: 'organizer', label: 'Organizer' },
  { value: 'jury', label: 'Jury' },
  { value: 'admin', label: 'Admin' },
]
const isRestrictedRole = computed(() => restrictedRoles.includes(form.value.fields.value.role))

watch(
  () => form.value.fields.value.role,
  (newRole) => {
    if (!restrictedRoles.includes(newRole)) {
      form.value.fields.value.activation_code = ''
      delete form.value.errors.value.activation_code
      form.value.errors.value = { ...form.value.errors.value }
    }
  },
)
</script>

<style scoped>
.register-fields {
  display: flex;
  flex-direction: column;
  gap: 1.1rem;
}

.form-hint {
  margin: 0;
}
</style>
