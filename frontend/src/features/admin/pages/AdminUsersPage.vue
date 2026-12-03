<template>
  <section class="page-shell moderation-page">
    <page-back-link to="/admin" label="Back to Admin hub" />
    <header>
      <p class="breadcrumb-label">Workspace / Admin / Users</p>
      <h1 class="text-4xl">User moderation</h1>
      <p class="section-subtitle">Change account roles and deactivate abusive accounts.</p>
    </header>

    <ui-input v-model="search" placeholder="Search username, name, or email" />
    <ui-query-block :query="usersQuery" title="users">
      <ui-query-field>
        <template #skeleton>
          <div class="table-skeleton">
            <ui-skeleton v-for="row in 5" :key="row" variant="rect" height="48px" />
          </div>
        </template>
        <div class="table-scroll">
          <table class="moderation-table">
            <thead>
              <tr v-for="group in table.getHeaderGroups()" :key="group.id">
                <th v-for="header in group.headers" :key="header.id">
                  <flex-render v-if="!header.isPlaceholder" :header="header" />
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in table.getRowModel().rows" :key="row.id">
                <td v-for="cell in row.getAllCells()" :key="cell.id">
                  <flex-render :cell="cell" />
                </td>
              </tr>
              <tr v-if="!table.getRowModel().rows.length">
                <td class="empty-cell" :colspan="columns.length">No matching users.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </ui-query-field>
    </ui-query-block>

    <ui-modal v-model="isRoleModalOpen" @close="selectedUser = null">
      <template #title>Change user role</template>
      <div v-if="selectedUser" class="modal-content">
        <p>{{ selectedUser.full_name || selectedUser.username }} ({{ selectedUser.username }})</p>
        <label class="form-field">
          <span>Role</span>
          <ui-select v-model="roleDraft" :options="roleOptions" />
        </label>
      </div>
      <template #footer>
        <ui-button variant="secondary" @click="isRoleModalOpen = false">Cancel</ui-button>
        <ui-button :disabled="isSaving" @click="saveRole">
          {{ isSaving ? 'Saving...' : 'Save role' }}
        </ui-button>
      </template>
    </ui-modal>

    <ui-confirm-modal
      v-if="pendingStatusUser"
      v-model="isStatusModalOpen"
      :title="pendingStatusUser.is_active ? 'Deactivate user?' : 'Activate user?'"
      :message="`Are you sure you want to ${pendingStatusUser.is_active ? 'deactivate' : 'activate'} ${pendingStatusUser.username}?`"
      :confirm-text="pendingStatusUser.is_active ? 'Deactivate' : 'Activate'"
      :confirm-variant="pendingStatusUser.is_active ? 'danger' : 'default'"
      :loading="isSaving"
      @confirm="toggleUserStatus"
      @cancel="pendingStatusUser = null"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, h, ref } from 'vue'
import { ArrowDown, ArrowUp, ArrowUpDown } from 'lucide-vue-next'
import {
  createSortedRowModel,
  FlexRender,
  rowSortingFeature,
  tableFeatures,
  useTable,
} from '@tanstack/vue-table'
import type { Column, ColumnDef } from '@tanstack/vue-table'
import UiButton from '@/components/ui/UiButton'
import UiConfirmModal from '@/components/ui/UiConfirmModal'
import UiInput from '@/components/ui/UiInput'
import UiModal from '@/components/ui/UiModal'
import UiSelect from '@/components/ui/UiSelect'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import PageBackLink from '@/components/shared/PageBackLink.vue'
import { useNotification } from '@/composables/useNotification'
import { useGetUserProfile } from '@/api/accounts/accounts'
import { useAdminUsers, useUpdateAdminUser, type ModeratedUser } from '../api/moderation'
import UserActionsPopover from '../components/UserActionsPopover.vue'

const usersQuery = useAdminUsers()
const users = computed(() => usersQuery.data.value ?? [])
const features = tableFeatures({
  rowSortingFeature,
  sortedRowModel: createSortedRowModel(),
})
const profileQuery = useGetUserProfile()
const currentUserId = computed(() => profileQuery.data.value?.id)
const { mutateAsync: updateUser } = useUpdateAdminUser()
const { showNotification } = useNotification()
const search = ref('')
const isSaving = ref(false)
const isRoleModalOpen = ref(false)
const isStatusModalOpen = ref(false)
const selectedUser = ref<ModeratedUser | null>(null)
const pendingStatusUser = ref<ModeratedUser | null>(null)
const roleDraft = ref('team')
const roleOptions: { value: ModeratedUser['role']; label: string }[] = [
  { value: 'team', label: 'Team' },
  { value: 'jury', label: 'Jury' },
  { value: 'organizer', label: 'Organizer' },
  { value: 'admin', label: 'Admin' },
]

const filteredUsers = computed(() => {
  const needle = search.value.trim().toLowerCase()
  if (!needle) return users.value
  return users.value.filter((user) =>
    [user.username, user.full_name, user.email].some((value) =>
      value.toLowerCase().includes(needle),
    ),
  )
})

const columns: ColumnDef<typeof features, ModeratedUser>[] = [
  {
    accessorKey: 'full_name',
    header: ({ column }) => sortableHeader('Name', column),
    cell: ({ row, getValue }) => h('span', String(getValue() || row.original.username)),
  },
  { accessorKey: 'username', header: ({ column }) => sortableHeader('Username', column) },
  { accessorKey: 'email', header: ({ column }) => sortableHeader('Email', column) },
  {
    accessorKey: 'role',
    header: ({ column }) => sortableHeader('Role', column),
    cell: ({ getValue }) => h('span', roleLabel(getValue() as ModeratedUser['role'])),
  },
  {
    accessorKey: 'is_active',
    header: ({ column }) => sortableHeader('Status', column),
    cell: ({ getValue }) => h('span', getValue() ? 'Active' : 'Inactive'),
  },
  {
    id: 'actions',
    header: 'Actions',
    cell: ({ row }) =>
      h(UserActionsPopover, {
        user: row.original,
        disabled: row.original.id === currentUserId.value,
        onEdit: openRoleModal,
        onToggle: openStatusModal,
      }),
  },
]

const table = useTable({ features, data: filteredUsers, columns })

function sortableHeader(label: string, column: Column<typeof features, ModeratedUser>) {
  const sort = column.getIsSorted()
  const SortIcon = sort === 'asc' ? ArrowUp : sort === 'desc' ? ArrowDown : ArrowUpDown
  return h('button', { class: 'sort-button', onClick: column.getToggleSortingHandler() }, [
    label,
    h(SortIcon, { size: 15, 'aria-hidden': true }),
  ])
}

function roleLabel(role: ModeratedUser['role']) {
  return roleOptions.find((option) => option.value === role)?.label ?? role
}

function openRoleModal(user: ModeratedUser) {
  selectedUser.value = user
  roleDraft.value = user.role
  isRoleModalOpen.value = true
}

function openStatusModal(user: ModeratedUser) {
  pendingStatusUser.value = user
  isStatusModalOpen.value = true
}

async function saveRole() {
  const role = roleOptions.find((option) => option.value === roleDraft.value)?.value
  if (!selectedUser.value || !role || role === selectedUser.value.role) return
  isSaving.value = true
  try {
    await updateUser({ id: selectedUser.value.id, data: { role } })
    showNotification('User role updated.', 'success')
    isRoleModalOpen.value = false
  } catch (error) {
    showNotification(
      error instanceof Error ? error.message : 'Unable to update user role.',
      'error',
    )
  } finally {
    isSaving.value = false
  }
}

async function toggleUserStatus() {
  if (!pendingStatusUser.value) return
  const user = pendingStatusUser.value
  isSaving.value = true
  try {
    await updateUser({ id: user.id, data: { is_active: !user.is_active } })
    showNotification(user.is_active ? 'User deactivated.' : 'User activated.', 'success')
    pendingStatusUser.value = null
    isStatusModalOpen.value = false
  } catch (error) {
    showNotification(
      error instanceof Error ? error.message : 'Unable to update user status.',
      'error',
    )
  } finally {
    isSaving.value = false
  }
}
</script>

<style scoped>
.moderation-page {
  display: grid;
  gap: 1rem;
}
.breadcrumb-label {
  color: var(--muted-foreground);
  font-size: var(--text-sm);
  font-weight: 700;
}
h1 {
  margin: 0;
}
.section-subtitle {
  margin: 0.35rem 0 0;
  color: var(--muted-foreground);
}
.table-scroll {
  overflow-x: auto;
  border: 1px solid var(--border);
  border-radius: 12px;
}
.moderation-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}
.moderation-table th,
.moderation-table td {
  padding: 0.75rem 0.9rem;
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
}
.moderation-table th {
  color: var(--muted-foreground);
  font-size: 0.85rem;
  font-weight: 700;
}
.sort-button {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0;
  border: 0;
  color: inherit;
  background: none;
  font: inherit;
  font-weight: inherit;
  cursor: pointer;
}
.moderation-table tbody tr:last-child td {
  border-bottom: 0;
}
.empty-cell {
  color: var(--muted-foreground);
  text-align: center;
}
.table-skeleton {
  display: grid;
  gap: 0.5rem;
}
.modal-content {
  display: grid;
  gap: 1rem;
}
.modal-content p {
  margin: 0;
  color: var(--muted-foreground);
}
.form-field {
  display: grid;
  gap: 0.4rem;
}
</style>
