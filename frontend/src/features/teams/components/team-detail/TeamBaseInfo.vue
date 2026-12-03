<template>
  <ui-card>
    <template #header>
      <div class="panel-header">
        <span class="step-marker">01</span>
        <div>
          <h2>Team info</h2>
          <p class="text-muted">Core identity, ownership, and directory status.</p>
        </div>
      </div>
    </template>

    <ui-query-block :query="props.query">
      <div class="info-grid">
        <div class="info-row">
          <span class="card-label">Name</span>
          <ui-query-field class="info-value-cell">
            <template #skeleton>
              <ui-skeleton variant="rect" height="16px" width="70%" />
            </template>

            <strong class="text-muted info-value">
              <ui-truncate :text="props.team?.name ?? ''" />
            </strong>
          </ui-query-field>
        </div>

        <div v-if="!props.team?.is_invited" class="info-row">
          <span class="card-label">Email</span>
          <ui-query-field class="info-value-cell">
            <template #skeleton>
              <ui-skeleton variant="rect" height="16px" width="70%" />
            </template>

            <strong class="text-muted info-value">{{ props.team?.email }}</strong>
          </ui-query-field>
        </div>

        <div v-if="!props.team?.is_invited" class="info-row">
          <span class="card-label">Organization</span>
          <ui-query-field class="info-value-cell">
            <template #skeleton>
              <ui-skeleton variant="rect" height="16px" width="70%" />
            </template>

            <strong class="text-muted info-value">{{ props.team?.organization || '-' }}</strong>
          </ui-query-field>
        </div>

        <div class="info-row">
          <span class="card-label">Captain</span>
          <ui-query-field class="info-value-cell">
            <template #skeleton>
              <ui-skeleton variant="rect" height="16px" width="50%" />
            </template>

            <strong v-if="props.team?.captain_id" class="info-value">
              <RouterLink :to="`/users/${props.team.captain_id}`" class="captain-link">
                {{ captainName }}
              </RouterLink> </strong
            ><strong v-else class="text-muted info-value">{{ captainName }}</strong>
          </ui-query-field>
        </div>

        <div class="info-row">
          <span class="card-label">Members count</span>
          <ui-query-field class="info-value-cell">
            <template #skeleton>
              <ui-skeleton variant="rect" height="16px" width="30%" />
            </template>

            <ui-badge variant="primary" class="info-badge">
              {{ props.team?.members_count ?? props.team?.members.length ?? 0 }}
              {{ (props.team?.members_count ?? props.team?.members.length) === 1 ? 'member' : 'members' }}
            </ui-badge>
          </ui-query-field>
        </div>

        <div class="info-row">
          <span class="card-label">Visibility</span>
          <ui-query-field class="info-value-cell">
            <template #skeleton>
              <ui-skeleton variant="rect" height="16px" width="40%" />
            </template>

            <ui-badge :variant="props.team?.is_public ? 'green' : 'gray'" class="info-badge">
              {{ props.team?.is_public ? 'Public team' : 'Private team' }}
            </ui-badge>
          </ui-query-field>
        </div>
      </div>
    </ui-query-block>

    <template #footer>
      <div class="info-actions">
        <p v-if="props.team?.is_invited" class="invitation-preview-note">
          You have a pending invitation to this team. Accept it from Teams → Invitations.
        </p>
        <ui-button
          v-if="props.team?.can_request_to_join && hasRole(user, 'team') && !joinRequestSent"
          size="md"
          :disabled="joinRequestLoading || props.team?.is_in_active_tournament"
          @click="sendJoinRequest"
        >
          <LoaderCircle class="animate-spin" v-if="joinRequestLoading" :size="22" />
          {{ joinRequestLoading ? 'Sending...' : 'Request to join this team' }}
        </ui-button>
        <ui-badge v-if="joinRequestSent" variant="green" role="status">
          Join request sent
        </ui-badge>
        <ui-badge
          v-if="props.team?.is_in_active_tournament && hasRole(user, 'team')"
          variant="orange"
          class="join-unavailable"
          role="status"
        >
          Requests are unavailable while this team is in an active tournament.
        </ui-badge>

        <ui-button
          v-if="canLeaveTeam"
          class="leave-team"
          variant="danger"
          size="md"
          @click="isLeaveConfirmOpen = true"
        >
          Leave team
        </ui-button>
      </div>
    </template>
  </ui-card>
  <ui-confirm-modal
    v-model="isLeaveConfirmOpen"
    title="Leave team?"
    confirm-text="Leave team"
    confirm-variant="danger"
    :loading="isLeaving"
    @confirm="leaveTeam"
  >
    <template #message>
      <p>
        You will lose access to this
        <ui-badge variant="red">team workspace</ui-badge>. You may need a new invitation to rejoin.
      </p>
    </template>
  </ui-confirm-modal>
</template>

<script setup lang="ts">
import UiButton from '@/components/ui/UiButton'
import UiCard from '@/components/ui/UiCard'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import UiSkeleton from '@/components/ui/UiSkeleton'
import UiTruncate from '@/components/ui/UiTruncate'
import UiBadge from '@/components/ui/UiBadge'
import { LoaderCircle } from 'lucide-vue-next'
import { computed, ref } from 'vue'
import UiConfirmModal from '@/components/ui/UiConfirmModal'
import { useNotification } from '@/composables/useNotification'
import { useCreateTeamJoinRequest, useLeaveTeam } from '@/api/teams/teams'
import { useGetUserProfile } from '@/api/accounts/accounts'
import { hasRole } from '@/shared/lib/permissions'
import type { Team } from '@/features/teams/types'
import type { QueryLike } from '@/composables/useQueryState'

interface Props {
  team?: Team
  query: QueryLike
  isCaptain: boolean
}

const props = defineProps<Props>()
const { showNotification, hideNotification } = useNotification()

const emit = defineEmits<{
  (e: 'leave'): void
}>()

const { data: user } = useGetUserProfile()

const captainName = computed(() => {
  const captain = props.team?.members.find((member) => member.id === props.team?.captain_id)
  return captain?.username || `User #${props.team?.captain_id}`
})

const canLeaveTeam = computed(() => props.team?.is_member && !props.isCaptain)
const joinRequestSent = ref(false)

// ── Join Request ────────────────────────────────────────────────────
const { mutate: sendJoinRequestMutate, isPending: joinRequestLoading } = useCreateTeamJoinRequest()

const sendJoinRequest = () => {
  if (!props.team || props.team.is_in_active_tournament || joinRequestLoading.value) return
  hideNotification()

  sendJoinRequestMutate(
    { pk: props.team?.id },
    {
      onSuccess: () => {
        joinRequestSent.value = true
        showNotification('Join request sent.', 'success')
      },
      onError: (error) => {
        showNotification(
          error.details?.team || error.message || 'Could not send the join request.',
          'error',
        )
      },
    },
  )
}

// ── Leave Team ────────────────────────────────────────────────────
const { mutate: leaveTeamMutate, isPending: isLeaving } = useLeaveTeam()
const isLeaveConfirmOpen = ref(false)

const leaveTeam = () => {
  if (!props.team) return
  hideNotification()

  leaveTeamMutate(
    { pk: props.team.id },
    {
      onSuccess: () => {
        isLeaveConfirmOpen.value = false
        emit('leave')
      },
      onError: (error) => {
        showNotification(error.message, 'error')
      },
    },
  )
}
</script>

<style scoped>
.panel-header {
  display: flex;
  align-items: flex-start;
  gap: 0.85rem;
}

.join-unavailable {
  max-width: 100%;
  white-space: normal;
  line-height: 1.4;
}

.invitation-preview-note {
  flex-basis: 100%;
  margin: 0;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
}

.join-unavailable :deep(.badge) {
  border-radius: var(--radius-sm);
}

.panel-header h2 {
  margin: 0;
  color: var(--foreground);
  font-family: var(--font-display);
  font-size: var(--text-xl);
  line-height: var(--text-xl--line-height);
  font-weight: 800;
}

.panel-header p {
  margin: 0;
}

.step-marker {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex: 0 0 auto;
  min-width: 2.15rem;
  height: 2.15rem;
  padding: 0 0.55rem;
  border-radius: 999px;
  background: var(--primary-soft);
  color: var(--primary);
  font-size: var(--text-xs);
  line-height: var(--text-xs--line-height);
  font-weight: 900;
  text-transform: uppercase;
}

.info-grid {
  display: grid;
  gap: 0;
  border-top: 1px solid var(--border);
}

.info-row {
  display: grid;
  grid-template-columns: minmax(0, 0.8fr) minmax(0, 1fr);
  gap: 0.75rem;
  padding: 0.8rem 0;
}

.info-row + .info-row {
  border-top: 1px solid var(--border);
}

.info-value {
  min-width: 0;
  overflow-wrap: anywhere;
}

.info-value-cell {
  min-width: 0;
}

.info-badge {
  width: max-content;
  max-width: 100%;
}

.captain-link {
  color: var(--primary);
  text-decoration: none;
  font-weight: 700;
}

.captain-link:hover {
  text-decoration: underline;
  text-underline-offset: 2px;
}

.info-actions {
  display: flex;
  gap: 0.55rem;
  flex-wrap: wrap;
}

.info-actions .leave-team {
  width: 100%;
}

@media (max-width: 520px) {
  .panel-header {
    gap: 0.65rem;
  }

  .panel-header p {
    margin-top: 0.2rem;
    font-size: var(--text-sm);
    line-height: var(--text-sm--line-height);
  }

  .info-row {
    grid-template-columns: minmax(0, 1fr);
    gap: 0.3rem;
    padding: 0.7rem 0;
  }

  .info-value {
    display: block;
    font-size: var(--text-base);
    line-height: var(--text-base--line-height);
  }

  .info-actions {
    flex-direction: column;
  }

  .info-actions > * {
    width: 100%;
  }
}
</style>
