<template>
  <section class="page-shell statistics-page">
    <header class="statistics-hero">
      <div class="breadcrumb-label">
        <span>Workspace</span>
        <span aria-hidden="true">/</span>
        <span>Profile</span>
        <span aria-hidden="true">/</span>
        <span>Statistics</span>
      </div>
      <h1 class="text-4xl">{{ user?.is_staff ? 'System statistics' : 'My statistics' }}</h1>
      <p class="section-subtitle text-base">
        A detailed view of your tournament and evaluation results.
      </p>
    </header>

    <ui-query-block :query="userQuery" title="profile">
      <template #error>
        <p class="error-text">Unable to load statistics right now. Please try again.</p>
      </template>
      <ui-query-field>
        <template #skeleton>
          <div class="stats-skeleton" aria-label="Loading statistics">
            <ui-skeleton v-for="item in 6" :key="item" variant="rect" height="180px" />
          </div>
        </template>
        <StatsSection v-if="user" :user="user" />
      </ui-query-field>
    </ui-query-block>
  </section>
</template>

<script setup lang="ts">
import { useGetUserProfile } from '@/api/accounts/accounts'
import StatsSection from '@/components/stats/StatsSection.vue'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { UiQueryBlock, UiQueryField } from '@/components/query'

const userQuery = useGetUserProfile()
const { data: user } = userQuery
</script>

<style scoped>
.statistics-page {
  display: grid;
  gap: 1.25rem;
}

.statistics-hero h1 {
  margin: 0;
  color: var(--foreground);
  font-family: var(--font-display);
  font-weight: 800;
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

.section-subtitle {
  margin: 0.45rem 0 0;
  color: var(--muted-foreground);
}

.stats-skeleton {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 0.75rem;
}

.error-text {
  color: var(--muted-foreground);
}
</style>
