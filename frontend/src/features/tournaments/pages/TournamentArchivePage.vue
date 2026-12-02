<template>
  <section class="page-shell archive-page">
    <page-back-link to="/tournaments" label="Back to tournaments" />
    <header class="archive-hero">
      <div class="breadcrumb-label">
        <span>Workspace</span>
        <span aria-hidden="true">/</span>
        <span>Tournaments</span>
        <span aria-hidden="true">/</span>
        <span>Archive</span>
      </div>
      <h1 class="text-4xl">Tournament archive</h1>
      <p class="section-subtitle text-base">
        Browse completed tournaments, final standings, rounds, and submissions.
      </p>
    </header>

    <div class="archive-rule" aria-hidden="true"></div>

    <ui-query-block :query="archiveQuery">
      <ui-query-field>
        <template #skeleton>
          <div class="archive-grid">
            <ui-card v-for="i in 6" :key="i" class="archive-card">
              <template #header>
                <ui-skeleton variant="rect" width="70%" height="24px" />
              </template>
              <ui-skeleton variant="rect" class="archive-description" height="56px" />
              <div class="archive-meta">
                <div class="archive-date">
                  <ui-skeleton variant="rect" width="70px" />
                  <ui-skeleton variant="rect" width="150px" />
                </div>
                <ui-skeleton variant="rect" width="90px" height="28px" />
              </div>
              <ui-skeleton variant="rect" width="100%" height="36px" />
            </ui-card>
          </div>
        </template>

        <template #default>
          <ui-empty-card v-if="isEmpty" message="No finished tournaments yet." />
          <div v-else class="archive-grid">
            <tournament-archive-card
              v-for="tournament in tournamentItems"
              :key="tournament.id"
              :tournament="tournament"
            />
          </div>
        </template>
      </ui-query-field>
    </ui-query-block>
  </section>
</template>

<script setup lang="ts">
import UiCard from '@/components/ui/UiCard'
import UiEmptyCard from '@/components/ui/UiEmptyCard'
import PageBackLink from '@/components/shared/PageBackLink.vue'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import { computed } from 'vue'
import { useListTournamentArchive } from '@/api/tournaments/tournaments'
import TournamentArchiveCard from '../components/tournament-archive/TournamentArchiveCard.vue'

const archiveQuery = useListTournamentArchive()
const { data: tournaments } = archiveQuery
const tournamentItems = computed(() => tournaments.value?.items ?? [])
const isEmpty = computed(() => tournamentItems.value.length === 0)
</script>

<style scoped>
.archive-page {
  gap: 1.4rem;
}

.archive-hero {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0;
}

.breadcrumb-label {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  margin-bottom: 0.75rem;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
  line-height: var(--text-sm--line-height);
  font-weight: 800;
  letter-spacing: 0.16em;
  text-transform: uppercase;
}

.archive-hero h1 {
  margin: 0;
  max-width: 760px;
  color: var(--foreground);
  font-family: var(--font-display);
  font-weight: 800;
}

.section-subtitle {
  margin: 0.45rem 0 0;
  max-width: 780px;
  color: var(--muted-foreground);
}

.archive-rule {
  height: 1px;
  margin: 0.2rem 0 0.4rem;
  background: var(--border);
}

.archive-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 1.25rem;
}

.archive-description {
  flex: 1;
  margin-bottom: 0;
  line-height: 1.5;
  word-break: break-word;
}

.archive-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  color: var(--muted-foreground);
}

.archive-date {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

@media (max-width: 768px) {
  .archive-meta {
    flex-direction: column;
    align-items: flex-start;
  }
}

@media (max-width: 760px) {
  .archive-page {
    padding: 1rem 1rem 2rem;
  }

  .archive-hero h1 {
    font-size: var(--text-3xl);
    line-height: var(--text-3xl--line-height);
  }

  .section-subtitle {
    font-size: var(--text-sm);
    line-height: var(--text-sm--line-height);
  }
}
</style>
