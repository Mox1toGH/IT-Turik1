<template>
  <div class="top-actions" v-if="canManageTournament && props.tournamentStatus !== 'finished'">
    <ui-button @click="isAddOpen = true">Add event</ui-button>
    <AddEventModal v-model="isAddOpen" :tournament-id="props.tournamentId" />
  </div>

  <section class="page-shell">
    <ui-query-block :query="eventsQuery" title="events">
      <ui-query-field>
        <template #skeleton>
          <events-list-skeleton />
        </template>

        <template #default>
          <ui-empty-card
            v-if="events.length === 0"
            title="No events scheduled yet"
            message="Events added to this tournament appear here."
          />
          <div v-else class="events-list">
            <ui-card v-for="event in events" :key="event.id" class="event-card">
              <div class="event-content">
                <div class="event-left-side">
                  <div class="event-icon">
                    <Flag :size="25" />
                  </div>

                  <div class="event-info">
                    <p class="event-title" :title="event.title">
                      {{ truncateText(event.title, 30) }}
                    </p>
                    <ui-expandable-text :text="event.description ?? '-'" :lines="2" />
                  </div>
                </div>

                <div class="event-right-side">
                  <p class="text-muted">
                    {{ formatDate(event.start_datetime, { showHours: true }) }}
                  </p>
                </div>
              </div>

              <div class="event-actions" v-if="canManageTournament">
                <ui-popover min-width="150px" header="Event actions">
                  <template #trigger>
                    <ui-button size="sm" variant="secondary" aria-label="Event actions">
                      <MoreHorizontal :size="18" />
                    </ui-button>
                  </template>
                  <template #default="{ close }">
                    <div class="event-menu-actions">
                      <ui-button
                        size="sm"
                        variant="secondary"
                        @click="
                          close();
                          openEdit(event.id);
                        "
                      >
                        Edit
                      </ui-button>
                      <ui-button
                        size="sm"
                        variant="danger"
                        @click="
                          close();
                          openDelete(event.id);
                        "
                      >
                        Delete
                      </ui-button>
                    </div>
                  </template>
                </ui-popover>
                <EditEventModal
                  v-if="editTargetId === event.id"
                  v-model="isEditOpen"
                  :event-id="event.id"
                  :tournament-id="props.tournamentId"
                  :title="event.title"
                  :description="event.description ?? '-'"
                  :start-date="event.start_datetime"
                  :event-type="event.type"
                  :link="event.link ?? ''"
                />
                <DeleteEventModal
                  v-if="deleteTargetId === event.id"
                  v-model="isDeleteOpen"
                  :event-id="event.id"
                  :tournament-id="props.tournamentId"
                  :title="event.title"
                />
              </div>
            </ui-card>
          </div>
        </template>
      </ui-query-field>
    </ui-query-block>
  </section>
</template>

<script setup lang="ts">
import UiCard from '@/components/ui/UiCard'
import UiEmptyCard from '@/components/ui/UiEmptyCard'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import UiExpandableText from '@/components/ui/UiExpandableText'
import EventsListSkeleton from './tournament-schedule/EventsListSkeleton.vue'
import { Flag } from 'lucide-vue-next'
import { formatDate } from '@/lib/date'
import EditEventModal from '../modals/EditEventModal.vue'
import DeleteEventModal from '../modals/DeleteEventModal.vue'
import AddEventModal from '../modals/AddEventModal.vue'
import { computed, ref, watch } from 'vue'
import UiButton from '@/components/ui/UiButton'
import UiPopover from '@/components/ui/UiPopover'
import { MoreHorizontal } from 'lucide-vue-next'
import { useGetUserProfile } from '@/api/accounts/accounts'
import { useListEvents } from '@/api/tournaments/tournaments'
import type { TournamentStatus } from '@/api/backendAPINinja.schemas.ts'
import { truncateText } from '@/lib/utils.ts'

interface Props {
  tournamentId: number
  tournamentStatus: TournamentStatus
}

const props = defineProps<Props>()
const userQuery = useGetUserProfile()
const { data: user } = userQuery
const canManageTournament = computed(
  () => user.value?.role === 'admin' || user.value?.role === 'organizer',
)

const isAddOpen = ref(false)
const isEditOpen = ref(false)
const isDeleteOpen = ref(false)
const editTargetId = ref<number | null>(null)
const deleteTargetId = ref<number | null>(null)

const openEdit = (id: number) => {
  editTargetId.value = id
  isEditOpen.value = true
}
const openDelete = (id: number) => {
  deleteTargetId.value = id
  isDeleteOpen.value = true
}

watch(isEditOpen, (val) => {
  if (!val) editTargetId.value = null
})
watch(isDeleteOpen, (val) => {
  if (!val) deleteTargetId.value = null
})

const eventsQuery = useListEvents({ tournament: props.tournamentId })
const events = computed(() => eventsQuery.data.value?.items ?? [])
</script>

<style scoped>
.event-card {
  position: relative;
}

.event-card::before {
  content: '';
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  left: -30px;
  width: 15px;
  height: 15px;
  border-radius: 50%;
  background: var(--primary);
}

.event-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}

.events-list {
  display: flex;
  flex-direction: column;
  gap: 0.7rem;
  padding-left: 20px;
  margin-left: 10px;
  border-left: 1px solid var(--border);
}

.event-icon {
  width: 50px;
  height: 50px;
  display: flex;
  justify-content: center;
  align-items: center;
  flex: 0 0 auto;
  background: var(--primary);
  color: var(--primary-foreground);
  border-radius: 50%;
}

.event-info {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  min-width: 0;
}

.event-title {
  margin: 0;
  font-weight: 700;
  overflow-wrap: anywhere;
}

.event-left-side,
.event-right-side {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.event-right-side p {
  margin: 0;
}

.top-actions,
.event-actions {
  display: flex;
  gap: 0.6rem;
  justify-content: end;
  margin-bottom: 1rem;
}

.event-actions {
  margin-bottom: 0;
  margin-top: 14px;
  padding-top: 7px;
  border-top: 1px solid var(--border);
}

.event-menu-actions {
  display: grid;
  gap: 0.35rem;
}

.event-menu-actions :deep(button) {
  justify-content: flex-start;
}
</style>
