import type { Notification } from '@/shared/types/notification'

export interface NotificationMessagePart {
  type: string
  id?: string
  text: string
}

export function getNotificationRedirectUrl(
  notification: Pick<Notification, 'event_type' | 'message'>,
): string | null {
  const type = notification.event_type
  const target = notification.message.match(/\[target:([a-z_]+):(\d+)(?::(\d+))?\]/)
  const targetType = target?.[1]
  const targetId = target?.[2]
  const parentId = target?.[3]

  if (type === 'team_invitation_received' && targetType === 'invitation' && targetId) {
    return `/teams?tab=invitations&highlightElem=team-invitation-${targetId}`
  }
  if (type === 'team_invitation_accepted' && targetType === 'user' && targetId && parentId) {
    return `/teams/${parentId}?tab=members&highlightElem=team-member-${targetId}`
  }
  if (type === 'team_invitation_declined' && targetType === 'invitation' && targetId && parentId) {
    return `/teams/${parentId}?tab=members&highlightElem=team-invitation-${targetId}`
  }
  if (
    (type === 'team_join_request_received' || type === 'team_join_request_accepted') &&
    targetType === 'team' &&
    targetId
  ) {
    return `/teams/${targetId}?tab=members&highlightElem=team-members-workspace-${targetId}`
  }
  if (type === 'team_join_request_declined' && targetType === 'team' && targetId) {
    return `/teams/${targetId}`
  }
  if (
    (type === 'team_member_removed' || type === 'team_member_left') &&
    targetType === 'user' &&
    targetId
  ) {
    return `/users/${targetId}`
  }
  if (type === 'news_published' && targetType === 'news' && targetId) {
    return `/news#news-${targetId}`
  }
  if (type === 'tournament_team_unregistered' && targetType === 'team' && targetId) {
    return `/teams/${targetId}`
  }
  if (
    [
      'tournament_team_registered',
      'tournament_team_disqualified',
      'tournament_team_reactivated',
    ].includes(type) &&
    targetType === 'tournament_team' &&
    targetId &&
    parentId
  ) {
    return `/tournaments/${parentId}?section=information&highlightElem=tournament-team-${targetId}`
  }
  if (
    [
      'tournament_round_started',
      'tournament_round_submissions_closed',
      'tournament_round_evaluated',
      'tournament_finished',
    ].includes(type) &&
    targetType === 'round' &&
    targetId &&
    parentId
  ) {
    return `/tournaments/${parentId}?section=rounds&highlightElem=tournament-round-${targetId}`
  }
  if (type === 'jury_assignment_received' && targetType === 'submission' && targetId) {
    return `/evaluation?submission_id=${targetId}&highlightElem=jury-assignment-${targetId}`
  }

  if (type === 'team_invitation_received') {
    const match = notification.message.match(/\[team:(\d+):.+?\]/)
    if (match) return `/teams/${match[1]}`
    return '/teams'
  }

  if (type.startsWith('team_')) {
    const match = notification.message.match(/\[team:(\d+):.+?\]/)
    if (match) return `/teams/${match[1]}`
    return '/teams'
  }
  if (type === 'news_published') {
    const match = notification.message.match(/\[news:(\d+):.+?\]/)
    if (match) return `/news#news-${match[1]}`
    return '/news'
  }
  if (type.startsWith('tournament_')) {
    return '/tournaments'
  }
  if (type === 'jury_assignment_received') {
    return '/evaluation'
  }
  return null
}

export function parseNotificationMessage(message: string): NotificationMessagePart[] {
  const parts: NotificationMessagePart[] = []
  const visibleMessage = message.replace(/\s*\[target:[a-z_]+:\d+(?::\d+)?\]\s*$/, '')
  const regex = /\[(user|team|news):(\d+):(.+?)\]/g
  let lastIndex = 0
  let match: RegExpExecArray | null

  while ((match = regex.exec(visibleMessage)) !== null) {
    if (match.index > lastIndex) {
      parts.push({ type: 'text', text: visibleMessage.substring(lastIndex, match.index) })
    }
    parts.push({
      type: match[1]!,
      id: match[2],
      text: match[3]!,
    })
    lastIndex = regex.lastIndex
  }

  if (lastIndex < visibleMessage.length) {
    parts.push({ type: 'text', text: visibleMessage.substring(lastIndex) })
  }

  return parts.length > 0 ? parts : [{ type: 'text', text: visibleMessage }]
}
