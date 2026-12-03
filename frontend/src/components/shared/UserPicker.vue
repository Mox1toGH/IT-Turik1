<template>
  <div class="user-picker">
    <label class="form-label" :for="searchId">{{ label }}</label>
    <ui-input
      :id="searchId"
      v-model="search"
      class="user-search"
      :placeholder="searchPlaceholder"
      :disabled="isLoading || isError"
      autocomplete="off"
    />

    <section class="selected-users" aria-live="polite">
      <p class="selected-heading">{{ selectedLabel }} ({{ selectedUsers.length }})</p>
      <ul class="selected-list">
        <li v-for="user in selectedUsers" :key="user.id" class="selected-user">
          <user-avatar
            :avatar="user.avatar"
            :username="user.username"
            :full-name="user.full_name ?? ''"
            :size="24"
          />
          <span>{{ user.full_name || user.username }}</span>
          <button
            type="button"
            class="remove-user"
            :aria-label="`Remove ${user.username} from selection`"
            @click="toggleUser(user.id)"
          >
            <X :size="15" aria-hidden="true" />
          </button>
        </li>
      </ul>
    </section>

    <div class="user-options" role="group" :aria-label="optionsLabel">
      <p v-if="isLoading" class="picker-message" role="status">{{ loadingMessage }}</p>
      <p v-else-if="isError" class="picker-message text-error" role="alert">
        {{ errorMessage }}
      </p>
      <p v-else-if="!users.length" class="picker-message" role="status">
        {{ emptyMessage }}
      </p>
      <p v-else-if="!filteredUsers.length" class="picker-message" role="status">
        {{ noResultsMessage }}
      </p>
      <label v-for="user in filteredUsers" :key="user.id" class="user-option">
        <input
          class="user-checkbox"
          type="checkbox"
          :checked="selectedIds.has(user.id)"
          @change="toggleUser(user.id)"
        />
        <span class="checkbox-control" aria-hidden="true"><Check :size="14" /></span>
        <user-avatar
          :avatar="user.avatar"
          :username="user.username"
          :full-name="user.full_name ?? ''"
          :size="36"
        />
        <span class="user-option-copy">
          <strong>{{ user.full_name || user.username }}</strong>
          <span>@{{ user.username }} · {{ user.email }}</span>
        </span>
      </label>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, useId } from 'vue'
import UiInput from '@/components/ui/UiInput'
import UserAvatar from '@/components/shared/UserAvatar.vue'
import { Check, X } from 'lucide-vue-next'

export interface UserPickerUser {
  id: number
  username: string
  email: string
  avatar?: string | null
  full_name?: string | null
}

const props = withDefaults(
  defineProps<{
    users: UserPickerUser[]
    label?: string
    searchPlaceholder?: string
    optionsLabel?: string
    selectedLabel?: string
    loadingMessage?: string
    errorMessage?: string
    emptyMessage?: string
    noResultsMessage?: string
    isLoading?: boolean
    isError?: boolean
  }>(),
  {
    label: 'Users',
    searchPlaceholder: 'Search by name, username, or email',
    optionsLabel: 'Available users',
    selectedLabel: 'Selected users',
    loadingMessage: 'Loading users…',
    errorMessage: 'Could not load users.',
    emptyMessage: 'No users are available to add.',
    noResultsMessage: 'No users match your search.',
    isLoading: false,
    isError: false,
  },
)

const selectedUserIds = defineModel<number[] | undefined>({ default: () => [] })
const searchId = `user-picker-search-${useId()}`
const search = ref('')
const selectedIds = computed(() => new Set(selectedUserIds.value ?? []))
const selectedUsers = computed(() => props.users.filter((user) => selectedIds.value.has(user.id)))
const filteredUsers = computed(() => {
  const query = search.value.trim().toLocaleLowerCase()
  if (!query) return props.users

  return props.users.filter((user) =>
    [user.full_name, user.username, user.email].some((value) =>
      value?.toLocaleLowerCase().includes(query),
    ),
  )
})

function toggleUser(userId: number) {
  const current = selectedUserIds.value ?? []
  selectedUserIds.value = selectedIds.value.has(userId)
    ? current.filter((id) => id !== userId)
    : [...current, userId]
}
</script>

<style scoped>
.user-picker {
  display: grid;
  gap: 0.65rem;
}

.user-search {
  width: 100%;
}

.selected-users {
  display: grid;
  gap: 0.5rem;
  min-height: 4.5rem;
}

.selected-heading,
.picker-message {
  margin: 0;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
}

.selected-list {
  display: flex;
  flex-wrap: nowrap;
  gap: 0.45rem;
  margin: 0;
  padding: 0;
  list-style: none;
  min-width: 0;
  overflow-x: auto;
}

.selected-user {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  max-width: 100%;
  padding: 0.3rem 0.4rem 0.3rem 0.65rem;
  border: 1px solid var(--border);
  border-radius: 999px;
  background: var(--subtle);
  color: var(--foreground);
  font-size: var(--text-sm);
}

.selected-user > span {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.remove-user {
  display: inline-grid;
  width: 1.5rem;
  height: 1.5rem;
  flex: 0 0 auto;
  place-items: center;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: var(--muted-foreground);
  cursor: pointer;
}

.remove-user:hover {
  background: var(--hover);
  color: var(--foreground);
}

.user-options {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 18rem), 1fr));
  align-content: start;
  gap: 0.45rem;
  max-height: 18rem;
  overflow: auto;
  padding: 0.5rem;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--card);
}

.picker-message {
  padding: 0.9rem;
}

.user-option {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-width: 0;
  padding: 0.65rem 0.75rem;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.user-option:hover {
  background: var(--subtle);
}

.user-checkbox {
  position: absolute;
  z-index: 1;
  width: 1.15rem;
  height: 1.15rem;
  margin: 0;
  opacity: 0;
  cursor: pointer;
}

.checkbox-control {
  display: grid;
  width: 1.15rem;
  height: 1.15rem;
  flex: 0 0 auto;
  place-items: center;
  border: 1px solid var(--border-strong, var(--border));
  border-radius: 0.3rem;
  background: var(--input, var(--card));
  color: var(--primary-foreground, #fff);
  transition:
    background-color 120ms ease,
    border-color 120ms ease,
    box-shadow 120ms ease;
}

.checkbox-control svg {
  opacity: 0;
}

.user-checkbox:checked + .checkbox-control {
  border-color: var(--primary);
  background: var(--primary);
}

.user-checkbox:checked + .checkbox-control svg {
  opacity: 1;
}

.user-checkbox:focus-visible + .checkbox-control {
  outline: 2px solid var(--ring);
  outline-offset: 2px;
}

.user-option-copy {
  display: grid;
  min-width: 0;
  gap: 0.15rem;
}

.user-option-copy strong,
.user-option-copy span {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-option-copy strong {
  color: var(--foreground);
  font-size: var(--text-sm);
}

.user-option-copy span {
  color: var(--muted-foreground);
  font-size: var(--text-xs);
}
</style>
