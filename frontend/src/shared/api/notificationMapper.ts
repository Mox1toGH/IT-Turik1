import type { NotificationResponse } from '@/api/backendAPINinja.schemas'
import type { Notification } from '@/shared/types/notification'

export function mapNotification(response: NotificationResponse): Notification {
  return {
    id: response.id,
    event_type: response.event_type,
    title: response.title,
    message: response.message,
    is_read: response.is_read,
    created_at: response.created_at,
  }
}
