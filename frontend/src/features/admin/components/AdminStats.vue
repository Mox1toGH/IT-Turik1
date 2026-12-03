<template>
  <div style="display: grid; gap: 0.75rem">
    <div class="kpi-grid">
      <StatCard label="Total Users" :value="stats.total_users" />
      <StatCard label="Total Teams" :value="stats.total_teams" />
      <StatCard label="Total Tournaments" :value="stats.total_tournaments" />
    </div>

    <div class="stats-grid">
      <div class="stats-card anim-stagger-1">
        <h3>User Growth (30d)</h3>
        <UserGrowthChart :points="stats.registrations_by_day" />
      </div>

      <div class="stats-card anim-stagger-2">
        <h3>Role Breakdown</h3>
        <RoleBreakdownPie
          v-if="stats.users_by_role.length"
          :items="stats.users_by_role"
          @select="goRoleCodes"
        />
        <p v-else class="chart-note">No user role data available.</p>
      </div>

      <div class="stats-card anim-stagger-3">
        <h3>Active vs Total Tournaments</h3>
        <MembersBarChart :items="tournamentBars" value-format="integer" @select="goTournaments" />
      </div>

      <div class="stats-card">
        <h3>Registrations by Day</h3>
        <HeatmapGridChart
          :cells="registrationHeatmap"
          caption="New registrations per day"
          unit="registrations"
          @select="goUsers"
        />
      </div>

      <div class="stats-card">
        <h3>Admin Focus Areas</h3>
        <p class="chart-note">Each bar uses a 0 to 100 percent scale; its label states the comparison.</p>
        <SegmentedProgressChart :items="focusSegments" show-scale @select="goRoleCodes" />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import StatCard from '@/components/shared/statistics/StatCard.vue'
import MembersBarChart from '@/components/shared/charts/MembersBarChart.vue'
import RoleBreakdownPie from '@/components/shared/charts/RoleBreakdownPie.vue'
import UserGrowthChart from '@/components/shared/charts/UserGrowthChart.vue'
import HeatmapGridChart from '@/components/shared/charts/HeatmapGridChart.vue'
import SegmentedProgressChart from '@/components/shared/charts/SegmentedProgressChart.vue'

interface AdminStats {
  total_users: number
  total_teams: number
  total_tournaments: number
  new_registrations_last_7_days: number
  new_registrations_last_30_days: number
  active_tournaments: number
  users_by_role: Array<{ role: string; count: number }>
  registrations_by_day: Array<{ date: string; count: number }>
}
interface Props {
  stats: AdminStats
}
const props = defineProps<Props>()
const router = useRouter()
const goRoleCodes = () => router.push('/admin/role-codes')
const goTournaments = () => router.push('/tournaments')
const goUsers = () => router.push('/profile')

const tournamentBars = computed(() => [
  { label: 'Active', value: props.stats.active_tournaments },
  { label: 'Total', value: props.stats.total_tournaments },
])

const registrationHeatmap = computed(() =>
  props.stats.registrations_by_day.map((day) => ({ label: day.date, value: day.count })),
)

const focusSegments = computed(() => [
  {
    label: 'Active / total tournaments',
    percent: Math.min(
      Math.max((props.stats.active_tournaments / Math.max(props.stats.total_tournaments, 1)) * 100, 0),
      100,
    ),
  },
  {
    label: 'Registrations: 7d / 30d',
    percent: Math.min(
      Math.max(
        (props.stats.new_registrations_last_7_days /
          Math.max(props.stats.new_registrations_last_30_days, 1)) *
          100,
        0,
      ),
      100,
    ),
  },
  {
    label: 'Teams / users',
    percent: Math.min(
      Math.max((props.stats.total_teams / Math.max(props.stats.total_users, 1)) * 100, 0),
      100,
    ),
  },
])
</script>

<style scoped>
.chart-note {
  margin: 0.4rem 0 0.6rem;
  color: var(--stats-muted);
  font-size: var(--text-sm);
}
</style>
