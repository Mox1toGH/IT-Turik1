<template>
  <div class="notification-dropdown-container" ref="dropdownContainer">
    <button class="notification-bell" @click="toggleDropdown" :class="{ active: isOpen }">
      <Bell class="icon" />
      <span v-if="unreadCount?.unread_count" class="badge">
        {{ unreadCount.unread_count > 99 ? '99+' : unreadCount.unread_count }}
      </span>
    </button>

    <div v-if="isOpen" class="dropdown-menu">
      <div class="dropdown-header">
        <h4>Notifications</h4>
        <div class="header-actions">
          <button
            v-if="hasUnread"
            class="action-link"
            @click="handleMarkAllRead"
            :disabled="isMarkingAll"
          >
            Mark read
          </button>
          <button
            v-if="hasNotifications"
            class="action-link danger"
            @click="handleDeleteAll"
            :disabled="isDeletingAll"
          >
            Delete all
          </button>
        </div>
      </div>

      <div class="dropdown-body">
        <ui-query-block :query="notificationsQuery">
          <template #error>
            <div class="state-message">Error loading</div>
          </template>

          <ui-query-field>
            <template #skeleton>
              <div class="state-message">Loading...</div>
            </template>
            <div v-if="isEmpty" class="state-message">There are currently no new notifications</div>
            <div v-else class="notifications-list">
              <div
                v-for="notification in unreadNotifications"
                :key="notification.id"
                class="notification-item is-unread"
                @click="markAsRead({ notificationId: notification.id })"
              >
                <div class="item-content">
                  <div class="item-title-row">
                    <span v-if="!notification.is_read" class="unread-dot"></span>
                    <span class="item-title">{{ notification.title }}</span>
                    <button
                      v-if="getRedirectUrl(notification)"
                      class="redirect-btn-mini"
                      @click.stop="handleNotificationClick(notification)"
                      title="Go to page"
                    >
                      <ExternalLink class="icon" />
                    </button>
                    <button
                      class="delete-btn-mini"
                      @click.stop="handleDelete(notification.id)"
                      title="Delete notification"
                    >
                      <Trash2 class="icon" />
                    </button>
                  </div>
                  <span class="item-message">
                    <template
                      v-for="(part, index) in parseMessage(notification.message)"
                      :key="index"
                    >
                      <a
                        v-if="part.type === 'user'"
                        :href="`/users/${part.id}`"
                        class="user-link"
                        @click.stop
                      >
                        {{ part.text }}
                      </a>
                      <router-link
                        v-else-if="part.type === 'team'"
                        :to="`/teams/${part.id}`"
                        class="user-link"
                        @click.stop
                      >
                        {{ part.text }}
                      </router-link>
                      <router-link
                        v-else-if="part.type === 'news'"
                        :to="`/news#news-${part.id}`"
                        class="user-link"
                        @click.stop
                      >
                        {{ part.text }}
                      </router-link>
                      <span v-else>{{ part.text }}</span>
                    </template>
                  </span>
                  <span class="item-date">{{ formatDate(notification.created_at) }}</span>
                </div>
              </div>
            </div>
          </ui-query-field>
        </ui-query-block>
      </div>

      <div class="dropdown-footer">
        <ui-button size="sm" variant="secondary" style="width: 100%" @click="goToAllNotifications">
          View all notifications
        </ui-button>
      </div>
    </div>
  </div>

  <ui-confirm-modal
    v-model="isConfirmModalOpen"
    :title="confirmModalConfig.title"
    :confirm-variant="confirmModalConfig.confirmVariant"
    :loading="isDeletingAll"
    @confirm="confirmModalConfig.onConfirm"
  >
    <template #message>
      <p v-if="confirmModalConfig.scope === 'all'">
        Delete <ui-badge variant="red">ALL notifications</ui-badge>? This cannot be undone.
      </p>
      <p v-else>Delete this <ui-badge variant="red">notification</ui-badge>?</p>
    </template>
  </ui-confirm-modal>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { Bell, ExternalLink, Trash2 } from 'lucide-vue-next'
import UiBadge from '@/components/ui/UiBadge'
import UiButton from '@/components/ui/UiButton'
import UiConfirmModal from '@/components/ui/UiConfirmModal'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import {
  useDeleteAllNotifications,
  useDeleteNotification,
  useGetUnreadNotificationCount,
  useListNotifications,
  useMarkAllNotificationsRead,
  useMarkNotificationRead,
} from '@/api/notifications/notifications'
import { mapNotification } from '@/shared/api/notificationMapper'
import type { Notification } from '@/shared/types/notification'
import { getNotificationRedirectUrl, parseNotificationMessage } from '@/shared/lib/notifications'
import { useNotification } from '@/composables/useNotification'
import { useUserStore } from '@/stores/user'

const isOpen = ref(false)
const dropdownContainer = ref<HTMLElement | null>(null)
const router = useRouter()
const userStore = useUserStore()
const isAuthenticated = computed(() => userStore.isAuthenticated)

const notificationsQuery = useListNotifications(undefined, {
  query: { enabled: isAuthenticated },
})
const notifications = computed(
  () => notificationsQuery.data.value?.items.map(mapNotification) ?? [],
)
const unreadCountQuery = useGetUnreadNotificationCount({
  query: { enabled: isAuthenticated },
})
const unreadCount = computed(() => {
  const count = unreadCountQuery.data.value?.unread_count
  return count === undefined ? undefined : { unread_count: count }
})
const { mutate: markAsRead } = useMarkNotificationRead()
const { mutate: markAllAsRead, isPending: isMarkingAll } = useMarkAllNotificationsRead()
const { mutate: deleteNotification } = useDeleteNotification()
const { mutate: deleteAllNotifications, isPending: isDeletingAll } = useDeleteAllNotifications()

// Confirmation Modal State
const isConfirmModalOpen = ref(false)
const confirmModalConfig = ref({
  title: '',
  scope: 'single' as 'single' | 'all',
  onConfirm: () => {},
  confirmVariant: 'danger' as const,
})

const { showNotification } = useNotification()

const unreadNotifications = computed(() => {
  return notifications.value.filter((n) => !n.is_read)
})

const hasUnread = computed(() => unreadNotifications.value.length > 0)
const hasNotifications = computed(() => notifications.value.length > 0)
const isEmpty = computed(() => unreadNotifications.value.length === 0)

const toggleDropdown = () => {
  isOpen.value = !isOpen.value
}

const closeDropdown = (e: MouseEvent) => {
  if (dropdownContainer.value && !dropdownContainer.value.contains(e.target as Node)) {
    isOpen.value = false
  }
}

const handleMarkAllRead = () => {
  markAllAsRead(void 0, {})
}

const handleDelete = (id: number) => {
  confirmModalConfig.value = {
    title: 'Delete Notification',
    scope: 'single',
    confirmVariant: 'danger',
    onConfirm: () => {
      deleteNotification(
        { notificationId: id },
        {
          onSuccess: () => {
            isConfirmModalOpen.value = false
          },
        },
      )
    },
  }
  isConfirmModalOpen.value = true
}

const handleDeleteAll = () => {
  confirmModalConfig.value = {
    title: 'Delete All Notifications',
    scope: 'all',
    confirmVariant: 'danger',
    onConfirm: () => {
      deleteAllNotifications(undefined, {
        onSuccess: () => {
          isConfirmModalOpen.value = false
        },
        onError: (error) => {
          showNotification(error.message, 'error')
        },
      })
    },
  }
  isConfirmModalOpen.value = true
}

const handleNotificationClick = (notification: Notification) => {
  if (!notification.is_read) {
    markAsRead({ notificationId: notification.id })
  }

  const url = getRedirectUrl(notification)
  if (url) {
    isOpen.value = false
    router.push(url)
  }
}

const getRedirectUrl = getNotificationRedirectUrl
const parseMessage = parseNotificationMessage

const goToAllNotifications = () => {
  isOpen.value = false
  router.push('/profile/notifications')
}

const formatDate = (dateStr: string) => {
  const date = new Date(dateStr)
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(date)
}

onMounted(() => {
  document.addEventListener('click', closeDropdown)
})

onUnmounted(() => {
  document.removeEventListener('click', closeDropdown)
})
</script>

<style scoped>
.notification-dropdown-container {
  position: relative;
}

.notification-bell {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  color: var(--foreground);
  background: transparent;
  border: none;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.notification-bell:hover,
.notification-bell.active {
  background-color: var(--secondary);
}

.notification-bell .icon {
  width: 20px;
  height: 20px;
}

.notification-bell .badge {
  position: absolute;
  top: -2px;
  right: -2px;
  background-color: var(--destructive);
  color: white;
  font-size: 0.65rem;
  font-weight: bold;
  padding: 2px 5px;
  border-radius: 10px;
  line-height: 1;
  min-width: 16px;
  text-align: center;
}

.dropdown-menu {
  position: absolute;
  top: calc(100% + 8px);
  right: -10px;
  width: 320px;
  background: var(--background);
  border: 1px solid var(--border);
  border-radius: 12px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  z-index: 100;
  overflow: hidden;
}

.dropdown-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  border-bottom: 1px solid var(--border);
}

.dropdown-header h4 {
  margin: 0;
  font-size: 1rem;
}

.action-link {
  background: none;
  border: none;
  color: var(--brand-600);
  font-size: 0.75rem;
  font-weight: 600;
  cursor: pointer;
  padding: 0;
  transition: color 0.2s;
}

.action-link:hover:not(:disabled) {
  text-decoration: underline;
  color: var(--brand-700);
}

.action-link.danger {
  color: var(--destructive);
}

.action-link.danger:hover:not(:disabled) {
  color: #c4000a;
}

.action-link:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.header-actions {
  display: flex;
  gap: 0.75rem;
}

.dropdown-body {
  max-height: 350px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.state-message {
  padding: 2rem;
  text-align: center;
  color: var(--muted-foreground);
  font-size: 0.9rem;
}

.notifications-list {
  display: flex;
  flex-direction: column;
}

.notification-item {
  padding: 0.75rem 1rem;
  border-bottom: 1px solid var(--border);
  transition: background-color 0.2s ease;
}

.notification-item:last-child {
  border-bottom: none;
}

.notification-item.is-unread {
  background: color-mix(in srgb, var(--brand-500) 5%, transparent);
  cursor: pointer;
}

.notification-item.is-unread:hover {
  background: color-mix(in srgb, var(--brand-500) 10%, transparent);
}

.item-content {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.item-title-row {
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

.unread-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background-color: var(--brand-500);
  flex-shrink: 0;
}

.item-title {
  font-weight: 600;
  font-size: 0.85rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  flex: 1;
}

.redirect-btn-mini {
  background: none;
  border: none;
  color: var(--muted-foreground);
  padding: 2px;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  flex-shrink: 0;
  opacity: 0;
}

.notification-item:hover .redirect-btn-mini {
  opacity: 1;
}

.redirect-btn-mini:hover {
  color: var(--brand-600);
  background: color-mix(in srgb, var(--brand-500) 10%, transparent);
}

.redirect-btn-mini .icon {
  width: 12px;
  height: 12px;
}

.delete-btn-mini {
  background: none;
  border: none;
  color: var(--muted-foreground);
  padding: 2px;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  flex-shrink: 0;
  opacity: 0;
}

.notification-item:hover .delete-btn-mini {
  opacity: 1;
}

.delete-btn-mini:hover {
  color: #c4000a;
  background: color-mix(in srgb, var(--destructive) 10%, transparent);
}

.delete-btn-mini .icon {
  width: 12px;
  height: 12px;
}

.item-message {
  font-size: 0.8rem;
  color: var(--foreground);
  display: -webkit-box;
  line-clamp: 2;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.item-date {
  font-size: 0.7rem;
  color: var(--muted-foreground);
}

.dropdown-footer {
  padding: 0.75rem;
  border-top: 1px solid var(--border);
  background: var(--muted);
}

.user-link {
  color: var(--brand-600);
  font-weight: 600;
  text-decoration: none;
  transition: color 0.2s;
}

.user-link:hover {
  color: var(--brand-700);
  text-decoration: underline;
}
</style>
