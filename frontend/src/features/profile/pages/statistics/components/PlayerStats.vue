<template>
  <div class="stats-grid">
    <div class="stats-card anim-stagger-1">
      <h3>Completed Tournament Results</h3>
      <p class="chart-note">Only finished tournaments count toward wins and losses.</p>
      <WinLossDonut :wins="stats.wins" :losses="stats.losses" @select="goTournaments" />
    </div>

    <div class="stats-card anim-stagger-2">
      <div class="card-head">
        <h3>Evaluation Dynamics</h3>
        <button
          v-if="stats.evaluation_count > 0"
          class="chip"
          @click="mode = mode === 'area' ? 'heat' : 'area'"
        >
          {{ mode === 'area' ? 'Heatmap' : 'Area' }}
        </button>
      </div>
      <p v-if="stats.evaluation_count === 0" class="stats-empty">No evaluations yet.</p>
      <ScoreAreaChart
        v-else-if="mode === 'area'"
        :points="trendPoints"
        @select="goTournaments"
      />
      <HeatmapGridChart
        v-else
        :cells="heatCells"
        caption="Evaluation scores by date"
        unit="score points"
        @select="goTournaments"
      />
    </div>

    <div class="stats-card">
      <h3>Performance Segments</h3>
      <p v-if="stats.total_tournaments === 0" class="stats-empty">
        No completed tournaments yet.
      </p>
      <template v-else>
        <p class="chart-note">Win rate is wins divided by completed tournaments.</p>
        <SegmentedProgressChart :items="progressItems" @select="goTournaments" />
      </template>
    </div>

    <StatCard class="anim-stagger-3" label="Tournaments" :value="stats.total_tournaments" />
    <StatCard class="anim-stagger-4" label="Win Rate" :value="`${stats.win_rate.toFixed(2)}%`" />
    <StatCard
      label="Average Score"
      :value="
        stats.evaluation_count > 0 ? stats.average_evaluation_score.toFixed(2) : 'No evaluations'
      "
    />
    <StatCard
      label="Current Team"
      :value="stats.current_team_name || 'No team'"
      :to="currentTeamTo"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import StatCard from '@/components/shared/statistics/StatCard.vue'
import WinLossDonut from '@/components/shared/charts/WinLossDonut.vue'
import ScoreAreaChart from '@/components/shared/charts/ScoreAreaChart.vue'
import SegmentedProgressChart from '@/components/shared/charts/SegmentedProgressChart.vue'
import HeatmapGridChart from '@/components/shared/charts/HeatmapGridChart.vue'

interface PlayerStats {
  total_tournaments: number
  wins: number
  losses: number
  win_rate: number
  average_evaluation_score: number
  evaluation_count: number
  evaluation_history: { id: number; evaluated_at: string; score: number }[]
  current_team_name: string | null
}

interface Props {
  stats: PlayerStats
  currentTeamTo?: string
}
const props = defineProps<Props>()
const router = useRouter()
const mode = ref<'area' | 'heat'>('area')
const goTournaments = () => {
  router.push('/tournaments')
}

const trendPoints = computed(() => {
  return props.stats.evaluation_history.map((evaluation) => ({
    label: new Date(evaluation.evaluated_at).toLocaleDateString(),
    date: evaluation.evaluated_at,
    value: evaluation.score,
  }))
})

const progressItems = computed(() => [
  { label: 'Win rate', percent: Math.min(Math.max(props.stats.win_rate, 0), 100) },
])

const heatCells = computed(() =>
  trendPoints.value.map((point) => ({
    label: point.label,
    value: point.value,
  })),
)
</script>

<style scoped>
.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.6rem;
}

.chip {
  border: 1px solid var(--border);
  background: transparent;
  color: var(--muted-foreground);
  border-radius: 999px;
  font-size: 0.72rem;
  padding: 0.2rem 0.5rem;
  cursor: pointer;
}

.stats-empty,
.chart-note {
  margin: 0.5rem 0 0;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
  line-height: var(--text-sm--line-height);
}
</style>
