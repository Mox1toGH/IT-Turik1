<template>
  <section class="page-shell moderation-page">
    <page-back-link to="/admin" label="Back to Admin hub" />
    <header>
      <p class="breadcrumb-label">Workspace / Admin / Teams</p>
      <h1 class="text-4xl">Team moderation</h1>
      <p class="section-subtitle">Rename teams or remove teams that violate the rules.</p>
    </header>

    <div class="table-toolbar">
      <ui-input v-model="search" placeholder="Search team, captain, or email" />
      <label class="page-size-control">
        Rows per page
        <ui-select
          v-model="pageSizeModel"
          :options="pageSizeOptions"
          side="top"
          min-width="120px"
        />
      </label>
    </div>
    <ui-query-block :query="teamsQuery" title="teams">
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
                <td class="empty-cell" :colspan="columns.length">No matching teams.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </ui-query-field>
    </ui-query-block>
    <div class="table-controls">
      <ui-pagination v-model="page" :total-items="totalTeams" :page-size="pageSize" />
    </div>

    <ui-modal v-model="isRenameModalOpen" @close="selectedTeam = null">
      <template #title>Rename team · {{ selectedTeam?.name }}</template>
      <div v-if="selectedTeam" class="modal-content">
        <form class="form-field" novalidate @submit.prevent="renameTeam">
          <label for="team-name">Team name</label>
          <ui-input id="team-name" v-model="nameDraft" autofocus required maxlength="255" />
        </form>
      </div>
      <template #footer>
        <ui-button variant="secondary" @click="isRenameModalOpen = false">Cancel</ui-button>
        <ui-button :disabled="isSaving || !nameDraft.trim()" @click="renameTeam">
          {{ isSaving ? 'Saving...' : 'Save name' }}
        </ui-button>
      </template>
    </ui-modal>

    <ui-confirm-modal
      v-if="pendingDelete"
      v-model="isDeleteModalOpen"
      :title="`Delete ${pendingDelete.name}?`"
      message="This permanently deletes the team and its team records."
      confirm-text="Delete team"
      confirm-variant="danger"
      :loading="isDeleting"
      @confirm="deleteTeam"
      @cancel="pendingDelete = null"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, h, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { ArrowDown, ArrowUp, ArrowUpDown } from 'lucide-vue-next'
import {
  createSortedRowModel,
  FlexRender,
  rowSortingFeature,
  tableFeatures,
  useTable,
} from '@tanstack/vue-table'
import type { Column, ColumnDef } from '@tanstack/vue-table'
import { useUpdateTeam, useDeleteTeam } from '@/api/teams/teams'
import type { AdminTeamListItemResponse } from '@/api/backendAPINinja.schemas'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import PageBackLink from '@/components/shared/PageBackLink.vue'
import UiButton from '@/components/ui/UiButton'
import UiConfirmModal from '@/components/ui/UiConfirmModal'
import UiInput from '@/components/ui/UiInput'
import UiModal from '@/components/ui/UiModal'
import UiPagination from '@/components/ui/UiPagination'
import UiSelect, { type SelectOption, type SelectOptionValue } from '@/components/ui/UiSelect'
import UiSkeleton from '@/components/ui/UiSkeleton'
import UiTruncate from '@/components/ui/UiTruncate'
import { useNotification } from '@/composables/useNotification'
import { useAdminTeams } from '../api/moderation'
import TeamActionsPopover from '../components/TeamActionsPopover.vue'

const page = ref(1)
const pageSize = ref(20)
const pageSizeOptions: SelectOption[] = [10, 20, 50, 100].map((value) => ({
  value,
  label: String(value),
}))
const pageSizeModel = computed<SelectOptionValue | SelectOptionValue[] | null>({
  get: () => pageSize.value,
  set: (value) => {
    if (Array.isArray(value)) return
    const nextPageSize = Number(value)
    if (Number.isInteger(nextPageSize) && nextPageSize > 0) {
      pageSize.value = nextPageSize
      page.value = 1
    }
  },
})
const search = ref('')
const teamsQuery = useAdminTeams(page, pageSize, search)
const teams = computed(() => teamsQuery.data.value?.items ?? [])
const totalTeams = computed(() => teamsQuery.data.value?.count ?? 0)
const features = tableFeatures({
  rowSortingFeature,
  sortedRowModel: createSortedRowModel(),
})
const { mutateAsync: updateTeamRequest } = useUpdateTeam()
const { mutateAsync: deleteTeamRequest } = useDeleteTeam()
const { showNotification } = useNotification()
const selectedTeam = ref<AdminTeamListItemResponse | null>(null)
const pendingDelete = ref<AdminTeamListItemResponse | null>(null)
const nameDraft = ref('')
const isRenameModalOpen = ref(false)
const isDeleteModalOpen = ref(false)
const isSaving = ref(false)
const isDeleting = ref(false)

watch([search, pageSize], () => {
  page.value = 1
})
watch(totalTeams, (count) => {
  const lastPage = Math.max(1, Math.ceil(count / pageSize.value))
  if (page.value > lastPage) page.value = lastPage
})

const columns: ColumnDef<typeof features, AdminTeamListItemResponse>[] = [
  {
    accessorKey: 'name',
    header: ({ column }) => sortableHeader('Team', column),
    cell: ({ row }) => h(UiTruncate, { text: row.original.name, class: 'team-name-truncate' }),
  },
  { accessorKey: 'email', header: ({ column }) => sortableHeader('Contact email', column) },
  {
    accessorKey: 'captain_id',
    header: ({ column }) => sortableHeader('Captain', column),
    cell: ({ row }) =>
      h(
        RouterLink,
        { to: `/users/${row.original.captain_id}`, class: 'captain-link' },
        () => row.original.captain_username,
      ),
  },
  {
    accessorKey: 'is_in_active_tournament',
    header: ({ column }) => sortableHeader('Tournament', column),
    cell: ({ row }) => {
      const name = row.original.active_tournament_name
      if (!name)
        return h('span', row.original.is_in_active_tournament ? 'Active tournament' : 'None')
      return h(UiTruncate, { text: name, class: 'tournament-name-truncate' })
    },
  },
  {
    id: 'actions',
    header: 'Actions',
    cell: ({ row }) =>
      h(TeamActionsPopover, {
        team: row.original,
        onRename: openRenameModal,
        onRemove: openDeleteModal,
      }),
  },
]

const table = useTable({ features, data: teams, columns })

function sortableHeader(label: string, column: Column<typeof features, AdminTeamListItemResponse>) {
  const sort = column.getIsSorted()
  const SortIcon = sort === 'asc' ? ArrowUp : sort === 'desc' ? ArrowDown : ArrowUpDown
  return h('button', { class: 'sort-button', onClick: column.getToggleSortingHandler() }, [
    label,
    h(SortIcon, { size: 15, 'aria-hidden': true }),
  ])
}

function openRenameModal(team: AdminTeamListItemResponse) {
  selectedTeam.value = team
  nameDraft.value = team.name
  isRenameModalOpen.value = true
}

function openDeleteModal(team: AdminTeamListItemResponse) {
  pendingDelete.value = team
  isDeleteModalOpen.value = true
}

async function renameTeam() {
  if (!selectedTeam.value) return
  const name = nameDraft.value.trim()
  if (!name || name === selectedTeam.value.name) {
    isRenameModalOpen.value = false
    return
  }
  isSaving.value = true
  try {
    await updateTeamRequest({ pk: selectedTeam.value.id, data: { name } })
    showNotification('Team name updated.', 'success')
    isRenameModalOpen.value = false
    await teamsQuery.refetch()
  } catch (error) {
    showNotification(error instanceof Error ? error.message : 'Unable to rename team.', 'error')
  } finally {
    isSaving.value = false
  }
}

async function deleteTeam() {
  if (!pendingDelete.value) return
  const team = pendingDelete.value
  isDeleting.value = true
  try {
    await deleteTeamRequest({ pk: team.id })
    showNotification('Team deleted.', 'success')
    pendingDelete.value = null
    isDeleteModalOpen.value = false
    await teamsQuery.refetch()
  } catch (error) {
    showNotification(error instanceof Error ? error.message : 'Unable to delete team.', 'error')
  } finally {
    isDeleting.value = false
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
  letter-spacing: 0.12em;
  text-transform: uppercase;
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
.team-name-truncate {
  max-width: 240px;
}
.captain-link {
  color: var(--primary);
  font-weight: 600;
  text-decoration: none;
}
.captain-link:hover {
  text-decoration: underline;
}
.tournament-name-truncate {
  max-width: 20ch;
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
.table-controls {
  margin-top: 0.25rem;
}
.table-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}
.table-toolbar :deep(.input) {
  flex: 1;
  min-width: 0;
  width: 100%;
}
.page-size-control {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  white-space: nowrap;
}
@media (max-width: 640px) {
  .table-toolbar {
    align-items: stretch;
    flex-direction: column;
  }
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
