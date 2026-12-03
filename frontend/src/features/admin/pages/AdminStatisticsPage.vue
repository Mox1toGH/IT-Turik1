<template>
  <section class="page-shell admin-statistics-page">
    <page-back-link to="/admin" label="Back to Admin hub" />
    <header>
      <div class="breadcrumb-label">
        <span>Workspace</span>
        <span aria-hidden="true">/</span>
        <span>Admin</span>
        <span aria-hidden="true">/</span>
        <span>Statistics</span>
      </div>
      <h1 class="text-4xl">System statistics</h1>
      <p class="section-subtitle">Users, teams, tournaments, and registration activity.</p>
    </header>

    <ui-query-block :query="statsQuery" title="admin statistics">
      <template #error>
        <p class="error-text">Unable to load system statistics right now. Please try again.</p>
      </template>
      <ui-query-field>
        <template #skeleton>
          <div class="stats-skeleton" aria-label="Loading statistics">
            <ui-skeleton v-for="item in 6" :key="item" variant="rect" height="180px" />
          </div>
        </template>
        <AdminStats v-if="stats" :stats="stats" />
      </ui-query-field>
    </ui-query-block>
  </section>
</template>

<script setup lang="ts">
import { useGetAdminStats } from '@/api/stats/stats'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import PageBackLink from '@/components/shared/PageBackLink.vue'
import UiSkeleton from '@/components/ui/UiSkeleton'
import AdminStats from '@/features/profile/pages/statistics/components/AdminStats.vue'
import '@/features/profile/pages/statistics/components/styles/stats.css'

const statsQuery = useGetAdminStats()
const { data: stats } = statsQuery
</script>

<style scoped>
.admin-statistics-page {
  display: grid;
  gap: 1.25rem;
}

.breadcrumb-label {
  display: flex;
  gap: 0.6rem;
  margin-bottom: 0.65rem;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

h1 {
  margin: 0;
  color: var(--foreground);
  font-family: var(--font-display);
  font-weight: 800;
}

.section-subtitle,
.error-text {
  color: var(--muted-foreground);
}

.section-subtitle {
  margin: 0.45rem 0 0;
}

.stats-skeleton {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 0.75rem;
}
</style>
