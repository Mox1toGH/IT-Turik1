<template>
  <div class="member-picker">
    <label class="form-label" for="initial-member-search">Initial members</label>
    <ui-input
      id="initial-member-search"
      v-model="search"
      class="member-search"
      placeholder="Search by name, username, or email"
      :disabled="isLoading || isError"
      autocomplete="off"
    />

    <section v-if="selectedUsers.length" class="selected-members" aria-live="polite">
      <p class="selected-heading">Selected members ({{ selectedUsers.length }})</p>
      <ul class="selected-list">
        <li v-for="user in selectedUsers" :key="user.id" class="selected-member">
          <span>{{ user.full_name || user.username }}</span>
          <button
            type="button"
            class="remove-member"
            :aria-label="`Remove ${user.username} from selected members`"
            @click="toggleUser(user.id)"
          >
            <X :size="15" aria-hidden="true" />
          </button>
        </li>
      </ul>
    </section>

    <div class="member-options" role="group" aria-label="Available users">
      <p v-if="isLoading" class="picker-message" role="status">Loading users…</p>
      <p v-else-if="isError" class="picker-message text-error" role="alert">
        Could not load users.
      </p>
      <p v-else-if="!users.length" class="picker-message" role="status">
        No other users are available to add.
      </p>
      <p v-else-if="!filteredUsers.length" class="picker-message" role="status">
        No users match your search.
      </p>
      <label v-for="user in filteredUsers" :key="user.id" class="member-option">
        <input
          type="checkbox"
          :checked="selectedIds.has(user.id)"
          @change="toggleUser(user.id)"
        />
        <span class="member-option-copy">
          <strong>{{ user.full_name || user.username }}</strong>
          <span>@{{ user.username }} · {{ user.email }}</span>
        </span>
      </label>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import UiInput from '@/components/ui/UiInput'
import { X } from 'lucide-vue-next'
import type { TeamUserListResponse } from '@/api/backendAPINinja.schemas'

const props = withDefaults(
  defineProps<{
    users?: TeamUserListResponse[]
    isLoading?: boolean
    isError?: boolean
  }>(),
  {
    users: () => [],
    isLoading: false,
    isError: false,
  },
)

const selectedMemberIds = defineModel<number[] | undefined>({ default: () => [] })
const search = ref('')
const selectedIds = computed(() => new Set(selectedMemberIds.value ?? []))
const selectedUsers = computed(() => props.users.filter((user) => selectedIds.value.has(user.id)))
const filteredUsers = computed(() => {
  const query = search.value.trim().toLocaleLowerCase()
  if (!query) return props.users

  return props.users.filter((user) =>
    [user.full_name, user.username, user.email]
      .filter(Boolean)
      .some((value) => value!.toLocaleLowerCase().includes(query)),
  )
})

function toggleUser(userId: number) {
  const current = selectedMemberIds.value ?? []
  selectedMemberIds.value = selectedIds.value.has(userId)
    ? current.filter((id) => id !== userId)
    : [...current, userId]
}
</script>

<style scoped>
.member-picker {
  display: grid;
  gap: 0.65rem;
}

.member-search {
  width: 100%;
}

.selected-members {
  display: grid;
  gap: 0.5rem;
}

.selected-heading,
.picker-message {
  margin: 0;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
}

.selected-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.selected-member {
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

.selected-member > span {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.remove-member {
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

.remove-member:hover {
  background: var(--hover);
  color: var(--foreground);
}

.member-options {
  display: grid;
  max-height: 18rem;
  overflow: auto;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--card);
}

.picker-message {
  padding: 0.9rem;
}

.member-option {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-width: 0;
  padding: 0.65rem 0.75rem;
  cursor: pointer;
}

.member-option + .member-option {
  border-top: 1px solid var(--border);
}

.member-option:hover {
  background: var(--subtle);
}

.member-option input {
  width: 1rem;
  height: 1rem;
  flex: 0 0 auto;
  accent-color: var(--primary);
}

.member-option-copy {
  display: grid;
  min-width: 0;
  gap: 0.15rem;
}

.member-option-copy strong,
.member-option-copy span {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.member-option-copy strong {
  color: var(--foreground);
  font-size: var(--text-sm);
}

.member-option-copy span {
  color: var(--muted-foreground);
  font-size: var(--text-xs);
}
</style>
