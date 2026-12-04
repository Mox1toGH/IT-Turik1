import { computed, ref, type ComputedRef, type Ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  useDeleteAllNotifications,
  useDeleteNotification,
  useGetUnreadNotificationCount,
  useListNotifications,
  useMarkAllNotificationsRead,
  useMarkNotificationRead,
} from '@/api/notifications/notifications'
import { mapNotification } from '@/shared/api/notificationMapper'
import {
  getNotificationRedirectUrl,
  parseNotificationMessage,
} from '@/shared/lib/notifications'
import type { Notification } from '@/shared/types/notification'
import { useNotification } from '@/composables/useNotification'
import type { QueryLike } from '@/composables/useQueryState'
import { useUserStore } from '@/stores/user'

export { getNotificationRedirectUrl, parseNotificationMessage } from '@/shared/lib/notifications'
export type { NotificationMessagePart } from '@/shared/lib/notifications'

export interface NotificationConfirmConfig {
  title: string
  scope: 'single' | 'all'
  onConfirm: () => void
  confirmVariant: 'danger'
}

export function formatNotificationDate(dateStr: string): string {
  const date = new Date(dateStr)
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(date)
}

export function formatNotificationEventType(eventType: string): string {
  return eventType
    .split('_')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}

const NOTIFICATION_CATEGORY_PREFIXES: { prefix: string; label: string }[] = [
  { prefix: 'team_', label: 'Teams' },
  { prefix: 'tournament_', label: 'Tournaments' },
  { prefix: 'round_', label: 'Rounds' },
  { prefix: 'submission_', label: 'Submissions' },
  { prefix: 'jury_', label: 'Evaluation' },
  { prefix: 'evaluation_', label: 'Evaluation' },
  { prefix: 'news_', label: 'News' },
]

export function getNotificationCategory(eventType: string): string {
  const match = NOTIFICATION_CATEGORY_PREFIXES.find(({ prefix }) => eventType.startsWith(prefix))
  return match?.label ?? 'Updates'
}

export interface UseNotificationsOptions {
  page?: Ref<number> | ComputedRef<number>
}

export interface UseNotificationsReturn {
  /** Query state consumed by `UiQueryBlock` for loading, error, and empty handling. */
  query: QueryLike
  notificationsData: ComputedRef<{ items: Notification[]; count: number } | undefined>
  unreadCount: ComputedRef<{ unread_count: number } | undefined>
  unreadNotifications: ComputedRef<Notification[]>
  hasUnread: ComputedRef<boolean>
  hasNotifications: ComputedRef<boolean>
  totalPages: ComputedRef<number>
  isMarkingAll: Ref<boolean>
  isDeletingAll: Ref<boolean>
  isConfirmModalOpen: Ref<boolean>
  confirmModalConfig: Ref<NotificationConfirmConfig>
  markAsRead: (params: { notificationId: number }) => void
  handleMarkRead: (id: number) => void
  handleMarkAllRead: () => void
  requestDeleteConfirm: (id: number) => void
  requestDeleteAllConfirm: () => void
  handleNotificationClick: (notification: Notification) => void
}

export function useNotifications(options?: UseNotificationsOptions): UseNotificationsReturn {
  const router = useRouter()
  const { showNotification } = useNotification()
  const userStore = useUserStore()
  const isAuthenticated = computed(() => userStore.isAuthenticated)

  const page = options?.page
  const listParams = page ? computed(() => ({ page: page.value })) : undefined
  const notificationsQuery = useListNotifications(listParams, {
    query: { enabled: isAuthenticated },
  })
  const notificationsData = computed(() => {
    const response = notificationsQuery.data.value
    return response
      ? { items: response.items.map(mapNotification), count: response.count }
      : undefined
  })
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

  const isConfirmModalOpen = ref(false)
  const confirmModalConfig = ref<NotificationConfirmConfig>({
    title: '',
    scope: 'single',
    onConfirm: () => {},
    confirmVariant: 'danger',
  })

  const unreadNotifications = computed(() => {
    return notificationsData.value?.items.filter((n) => !n.is_read) || []
  })

  const hasUnread = computed(() => unreadNotifications.value.length > 0)
  const hasNotifications = computed(() => (notificationsData.value?.items.length ?? 0) > 0)

  const totalPages = computed(() => {
    if (!notificationsData.value?.count) return 1
    return Math.ceil(notificationsData.value.count / 10)
  })

  const markAsReadNotification = (params: { notificationId: number }): void => {
    markAsRead(params)
  }

  const handleMarkRead = (id: number): void => {
    markAsReadNotification({ notificationId: id })
  }

  const handleMarkAllRead = (): void => {
    markAllAsRead(void 0, {
      onSuccess: () => showNotification('All notifications marked as read', 'success'),
      onError: (error) => showNotification(error.message, 'error'),
    })
  }

  const requestDeleteConfirm = (id: number): void => {
    confirmModalConfig.value = {
      title: 'Delete Notification',
      scope: 'single',
      confirmVariant: 'danger',
      onConfirm: () => {
        deleteNotification(
          { notificationId: id },
          {
            onSuccess: () => {
              showNotification('Notification deleted', 'success')
              isConfirmModalOpen.value = false
            },
          },
        )
      },
    }
    isConfirmModalOpen.value = true
  }

  const requestDeleteAllConfirm = (): void => {
    confirmModalConfig.value = {
      title: 'Delete All Notifications',
      scope: 'all',
      confirmVariant: 'danger',
      onConfirm: () => {
        deleteAllNotifications(undefined, {
          onSuccess: () => {
            showNotification('All notifications deleted', 'success')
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

  const handleNotificationClick = (notification: Notification): void => {
    if (!notification.is_read) {
      handleMarkRead(notification.id)
    }

    const url = getNotificationRedirectUrl(notification)
    if (url) {
      router.push(url)
    }
  }

  return {
    query: notificationsQuery,
    notificationsData,
    unreadCount,
    unreadNotifications,
    hasUnread,
    hasNotifications,
    totalPages,
    isMarkingAll,
    isDeletingAll,
    isConfirmModalOpen,
    confirmModalConfig,
    markAsRead: markAsReadNotification,
    handleMarkRead,
    handleMarkAllRead,
    requestDeleteConfirm,
    requestDeleteAllConfirm,
    handleNotificationClick,
  }
}
