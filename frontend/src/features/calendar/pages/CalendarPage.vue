<template>
  <section class="page-shell calendar-page">
    <section class="calendar-hero">
      <div>
        <div class="breadcrumb-label">
          <span>Workspace</span>
          <span aria-hidden="true">/</span>
          <span>Calendar</span>
        </div>
        <h1>Calendar</h1>
        <p class="sub">
          Events, consultations, deadlines and round milestones across your tournaments.
        </p>
      </div>
      <div class="gcal-actions">
        <template v-if="gcalLoading">
          <ui-button size="sm" variant="secondary" disabled>
            <LoaderCircle class="gcal-icon animate-spin" :size="16" />
            Loading…
          </ui-button>
        </template>
        <template v-else-if="gcalConnected">
          <ui-button
            size="sm"
            variant="ghost"
            @click="exportAll"
            :disabled="isExporting || !hasItems"
          >
            <google-calendar-icon class="gcal-icon" />
            {{ isExporting ? 'Exporting…' : 'Export All to Google' }}
          </ui-button>
          <ui-button size="sm" variant="danger" @click="disconnectGcal"> Disconnect </ui-button>
        </template>
        <template v-else>
          <ui-button size="sm" variant="secondary" @click="connectGcal">
            <google-calendar-icon class="gcal-icon" />
            Connect Google Calendar
          </ui-button>
        </template>
      </div>
    </section>

    <section class="calendar-content">
      <ui-query-block :query="calendarQuery">
        <template #error="{ errorCode }">
          <div class="calendar-error">
            <p>Failed to load calendar data (code: {{ errorCode }})</p>
          </div>
        </template>
        <ui-query-field>
          <template #skeleton>
            <div class="calendar-skeleton">
              <div class="skeleton-nav">
                <ui-skeleton variant="rect" width="32px" height="32px" />
                <ui-skeleton variant="rect" width="180px" height="24px" />
                <ui-skeleton variant="rect" width="32px" height="32px" />
              </div>
              <div class="skeleton-grid">
                <ui-skeleton v-for="i in 42" :key="i" variant="rect" height="90px" />
              </div>
            </div>
          </template>

          <template #default>
            <ui-empty-card
              v-if="isEmpty"
              title="No upcoming events or deadlines"
              message="Join a tournament to see its schedule here."
            >
              <template #icon>
                <Calendar class="empty-icon" />
              </template>
            </ui-empty-card>
            <schedule-calendar
              v-else
              :events="events"
              :rounds="rounds"
              :gcal-connected="gcalConnected"
              @export-event="exportEvent"
              @export-round="exportRound"
            />
          </template>
        </ui-query-field>
      </ui-query-block>
    </section>
  </section>
</template>

<script setup lang="ts">
import UiButton from '@/components/ui/UiButton'
import UiEmptyCard from '@/components/ui/UiEmptyCard'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import { Calendar, LoaderCircle } from 'lucide-vue-next'
import GoogleCalendarIcon from '@/icons/GoogleCalendarIcon.vue'
import ScheduleCalendar from '../components/ScheduleCalendar.vue'
import { computed, onMounted, ref } from 'vue'
import {
  connectGoogleCalendar,
  disconnectGoogleCalendar,
  getGoogleCalendarStatus,
} from '@/api/accounts/accounts'
import { exportToGoogleCalendar, useGetMyCalendar } from '@/api/tournaments/tournaments'
import type { CalendarEvent, CalendarRound } from '@/shared/types/calendar'

const calendarQuery = useGetMyCalendar()
const { data } = calendarQuery

const events = computed(() => data.value?.events ?? [])
const rounds = computed(() => data.value?.rounds ?? [])
const hasItems = computed(() => events.value.length > 0 || rounds.value.length > 0)
const isEmpty = computed(() => !hasItems.value)

const gcalConnected = ref(false)
const gcalLoading = ref(true)
const isExporting = ref(false)

onMounted(async () => {
  try {
    const status = await getGoogleCalendarStatus()
    gcalConnected.value = status.connected
  } catch {
    gcalConnected.value = false
  } finally {
    gcalLoading.value = false
  }
})

async function connectGcal() {
  try {
    const { auth_url } = await connectGoogleCalendar()
    window.location.href = auth_url
  } catch (e) {
    console.error('Failed to get Google Calendar auth URL', e)
  }
}

async function disconnectGcal() {
  try {
    await disconnectGoogleCalendar()
    gcalConnected.value = false
  } catch (e) {
    console.error('Failed to disconnect Google Calendar', e)
  }
}

async function exportAll() {
  if (isExporting.value) return
  isExporting.value = true
  try {
    const eventIds = (events.value as CalendarEvent[]).map((event) => event.id)
    const roundIds = (rounds.value as CalendarRound[]).map((round) => round.id)
    await exportToGoogleCalendar({
      event_ids: eventIds,
      round_ids: roundIds,
    })
  } catch (e) {
    console.error('Export failed', e)
  } finally {
    isExporting.value = false
  }
}

async function exportEvent(eventId: number) {
  try {
    await exportToGoogleCalendar({ event_ids: [eventId] })
  } catch (e) {
    console.error('Export event failed', e)
  }
}

async function exportRound(roundId: number) {
  try {
    await exportToGoogleCalendar({ round_ids: [roundId] })
  } catch (e) {
    console.error('Export round failed', e)
  }
}
</script>

<style scoped>
.calendar-page {
  display: grid;
  gap: 1rem;
}

.calendar-hero {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 1rem;
  flex-wrap: wrap;
}

.breadcrumb-label {
  display: inline-flex;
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

.gcal-actions {
  display: flex;
  gap: 0.5rem;
  align-items: center;
  flex-wrap: wrap;
}

.gcal-icon {
  width: 16px;
  height: 16px;
}

.eyebrow {
  margin: 0;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--muted-foreground);
}

h1 {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.4rem, 1.3vw + 1rem, 2rem);
}

.sub {
  margin: 0.5rem 0 0;
  color: var(--muted-foreground);
}

.calendar-skeleton {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.skeleton-nav {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
}

.skeleton-grid {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 1px;
}

.calendar-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 300px;
  gap: 0.5rem;
  text-align: center;
}

.empty-icon {
  width: 48px;
  height: 48px;
  color: var(--muted-foreground);
  opacity: 0.5;
}
</style>
