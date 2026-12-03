<template>
  <section class="page-shell moderation-page">
    <page-back-link to="/admin" label="Back to Admin hub" />
    <header>
      <p class="breadcrumb-label">Workspace / Admin / Teams</p>
      <h1 class="text-4xl">Team moderation</h1>
      <p class="section-subtitle">Rename teams or remove teams that violate the rules.</p>
    </header>

    <ui-input v-model="search" placeholder="Search team, captain, or email" />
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

    <ui-modal v-model="isRenameModalOpen" @close="selectedTeam = null">
      <template #title>Rename team</template>
      <div v-if="selectedTeam" class="modal-content">
        <p>{{ selectedTeam.name }}</p>
        <form class="form-field" @submit.prevent="renameTeam">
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
      title="Delete team?"
      :message="`This permanently deletes ${pendingDelete.name} and its team records.`"
      confirm-text="Delete team"
      confirm-variant="danger"
      :loading="isDeleting"
      @confirm="deleteTeam"
      @cancel="pendingDelete = null"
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
import { useListTeams, useUpdateTeam, useDeleteTeam } from '@/api/teams/teams'
import type { ListTeamsItemResponse } from '@/api/backendAPINinja.schemas'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import PageBackLink from '@/components/shared/PageBackLink.vue'
import UiButton from '@/components/ui/UiButton'
import UiConfirmModal from '@/components/ui/UiConfirmModal'
import UiInput from '@/components/ui/UiInput'
import UiModal from '@/components/ui/UiModal'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { useNotification } from '@/composables/useNotification'
import TeamActionsPopover from '../components/TeamActionsPopover.vue'

const teamsQuery = useListTeams({ page: 1, page_size: 100 })
const teams = computed(() => teamsQuery.data.value?.items ?? [])
const features = tableFeatures({
  rowSortingFeature,
  sortedRowModel: createSortedRowModel(),
})
const { mutateAsync: updateTeamRequest } = useUpdateTeam()
const { mutateAsync: deleteTeamRequest } = useDeleteTeam()
const { showNotification } = useNotification()
const search = ref('')
const selectedTeam = ref<ListTeamsItemResponse | null>(null)
const pendingDelete = ref<ListTeamsItemResponse | null>(null)
const nameDraft = ref('')
const isRenameModalOpen = ref(false)
const isDeleteModalOpen = ref(false)
const isSaving = ref(false)
const isDeleting = ref(false)

const filteredTeams = computed(() => {
  const needle = search.value.trim().toLowerCase()
  if (!needle) return teams.value
  return teams.value.filter(
    (team) =>
      [team.name, team.email].some((value) => value.toLowerCase().includes(needle)) ||
      String(team.captain_id).includes(needle),
  )
})

const columns: ColumnDef<typeof features, ListTeamsItemResponse>[] = [
  { accessorKey: 'name', header: ({ column }) => sortableHeader('Team', column) },
  { accessorKey: 'email', header: ({ column }) => sortableHeader('Contact email', column) },
  {
    accessorKey: 'captain_id',
    header: ({ column }) => sortableHeader('Captain', column),
    cell: ({ getValue }) => h('span', `User #${getValue()}`),
  },
  {
    accessorKey: 'is_in_active_tournament',
    header: ({ column }) => sortableHeader('Tournament', column),
    cell: ({ getValue }) => h('span', getValue() ? 'Active tournament' : 'None'),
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

const table = useTable({ features, data: filteredTeams, columns })

function sortableHeader(label: string, column: Column<typeof features, ListTeamsItemResponse>) {
  const sort = column.getIsSorted()
  const SortIcon = sort === 'asc' ? ArrowUp : sort === 'desc' ? ArrowDown : ArrowUpDown
  return h('button', { class: 'sort-button', onClick: column.getToggleSortingHandler() }, [
    label,
    h(SortIcon, { size: 15, 'aria-hidden': true }),
  ])
}

function openRenameModal(team: ListTeamsItemResponse) {
  selectedTeam.value = team
  nameDraft.value = team.name
  isRenameModalOpen.value = true
}

function openDeleteModal(team: ListTeamsItemResponse) {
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
