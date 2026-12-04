<template>
  <section class="edit-tournament-page page-shell">
    <edit-tournament-hero :tournament-id="tournamentId" />
    <div id="tournament-edit-details">
      <edit-tournament-form :tournament-id="tournamentId" />
    </div>
  </section>
</template>

<script setup lang="ts">
import EditTournamentHero from '../components/tournament-edit/EditTournamentHero.vue'
import EditTournamentForm from '../components/tournament-form/EditTournamentForm.vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const tournamentId = Number(route.params.id)
</script>

<style scoped>
.edit-tournament-page {
  gap: 1.4rem;
}

@media (max-width: 760px) {
  .edit-tournament-page {
    padding: 1rem 1rem 2rem;
  }
}
</style>
