<template>
  <section id="tournament-management" class="management-page" aria-label="Tournament management">
    <ManagementActionCard
      title="Tournament banner"
      description="Upload or remove the image displayed at the top of this tournament."
    >
      <template #action>
        <ui-button variant="secondary" size="sm" @click="isBannerModalOpen = true">
          Edit banner
        </ui-button>
      </template>
    </ManagementActionCard>
    <ManagementActionCard
      title="Edit tournament"
      description="Update the tournament name, schedule, and participation settings."
    >
      <template #action>
        <ui-button as-link variant="secondary" size="sm" :to="`/tournaments/${tournamentId}/edit`">
          Edit tournament
        </ui-button>
      </template>
    </ManagementActionCard>
    <ManagementActionCard
      title="Export tournament data"
      description="Download an Excel workbook with tournament, team, and participant details."
    >
      <template #action>
        <ui-button variant="secondary" size="sm" :disabled="isExporting" @click="handleExport">
          <download-icon :size="16" aria-hidden="true" />
          {{ isExporting ? 'Preparing XLSX…' : 'Export XLSX' }}
        </ui-button>
      </template>
    </ManagementActionCard>
    <ManageZoneCard :tournament-id="tournamentId" />
    <UpdateBannerModal v-model="isBannerModalOpen" :tournament-id="tournamentId" />
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Download as DownloadIcon } from 'lucide-vue-next'
import UiButton from '@/components/ui/UiButton'
import ManagementActionCard from '@/components/shared/ManagementActionCard.vue'
import ManageZoneCard from './ManageZoneCard.vue'
import UpdateBannerModal from './modals/UpdateBannerModal.vue'
import { exportTournamentData } from '@/api/tournaments/tournaments'
import { useNotification } from '@/composables/useNotification'
import { downloadTournamentWorkbook } from '../../utils/tournamentWorkbook'

const props = defineProps<{ tournamentId: number }>()
const isBannerModalOpen = ref(false)
const isExporting = ref(false)
const { showNotification } = useNotification()

async function handleExport() {
  if (isExporting.value) return

  isExporting.value = true
  try {
    const exportData = await exportTournamentData(props.tournamentId)
    await downloadTournamentWorkbook(exportData)
    showNotification('Tournament workbook downloaded.', 'success')
  } catch {
    showNotification('Failed to export tournament data.', 'error')
  } finally {
    isExporting.value = false
  }
}
</script>

<style scoped>
.management-page {
  display: grid;
  gap: 1rem;
}
</style>
