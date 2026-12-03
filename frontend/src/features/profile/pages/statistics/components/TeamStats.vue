<template>
  <div class="stats-grid">
    <div class="stats-card anim-stagger-1">
      <h3>Team Members Evaluation</h3>
      <MembersBarChart
        v-if="memberSeries.length > 0"
        :items="memberSeries"
        @select="goTeam"
      />
      <p v-else class="stats-empty">No member evaluations yet.</p>
    </div>

    <div class="stats-card anim-stagger-2">
      <h3>Team Win Rate</h3>
      <p class="chart-note">Wins divided by completed tournaments.</p>
      <WinRateRadial :rate="stats.win_rate" />
    </div>

    <div class="stats-card">
      <h3>Team Readiness</h3>
      <p class="chart-note">
        Win rate = wins divided by completed tournaments. Evaluated members = members with scores
        divided by active members.
      </p>
      <SegmentedProgressChart :items="readinessItems" @select="goTeam" />
    </div>

    <StatCard class="anim-stagger-3" label="Active Members" :value="stats.active_members_count" />
    <StatCard
      class="anim-stagger-4"
      label="Top Player"
      :value="stats.top_player?.username || 'No data'"
      :to="stats.top_player ? `/users/${stats.top_player.id}` : undefined"
      :hint="
        stats.top_player
          ? `Avg score: ${stats.top_player.average_evaluation_score.toFixed(2)}`
          : 'No scored submissions'
      "
    />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import StatCard from '@/components/shared/statistics/StatCard.vue'
import MembersBarChart from '@/components/shared/charts/MembersBarChart.vue'
import WinRateRadial from '@/components/shared/charts/WinRateRadial.vue'
import SegmentedProgressChart from '@/components/shared/charts/SegmentedProgressChart.vue'

interface TeamStats {
  win_rate: number
  active_members_count: number
  evaluated_members: {
    id: number
    username: string
    average_evaluation_score: number
    evaluation_count: number
  }[]
  top_player: {
    id: number
    username: string
    average_evaluation_score: number
  } | null
}
interface Props {
  stats: TeamStats
}

const props = defineProps<Props>()
const router = useRouter()
const goTeam = () => router.push('/teams')

const memberSeries = computed(() => {
  return props.stats.evaluated_members.map((member) => ({
    label: member.username,
    value: member.average_evaluation_score,
  }))
})

const readinessItems = computed(() => [
  { label: 'Win rate', percent: Math.min(Math.max(props.stats.win_rate, 0), 100) },
  ...(props.stats.active_members_count > 0
    ? [
        {
          label: 'Members evaluated',
          percent: Math.min(
            Math.max(
              (props.stats.evaluated_members.length / props.stats.active_members_count) * 100,
              0,
            ),
            100,
          ),
        },
      ]
    : []),
])
</script>

<style scoped>
.stats-empty,
.chart-note {
  margin: 0.5rem 0 0;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
  line-height: var(--text-sm--line-height);
}
</style>
