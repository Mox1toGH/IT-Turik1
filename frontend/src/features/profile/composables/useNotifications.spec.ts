import { describe, expect, it } from 'vitest'
import { getNotificationRedirectUrl, parseNotificationMessage } from './useNotifications'

describe('getNotificationRedirectUrl', () => {
  it.each([
    [
      'team_invitation_received',
      '[target:invitation:41:12]',
      '/teams?tab=invitations&highlightElem=team-invitation-41',
    ],
    [
      'team_invitation_accepted',
      '[target:user:23:12]',
      '/teams/12?tab=members&highlightElem=team-member-23',
    ],
    [
      'team_invitation_declined',
      '[target:invitation:42:12]',
      '/teams/12?tab=members&highlightElem=team-invitation-42',
    ],
    [
      'team_join_request_received',
      '[target:team:12]',
      '/teams/12?tab=members&highlightElem=team-members-workspace-12',
    ],
    [
      'team_join_request_accepted',
      '[target:team:12]',
      '/teams/12?tab=members&highlightElem=team-members-workspace-12',
    ],
    ['team_join_request_declined', '[target:team:12]', '/teams/12'],
    ['team_member_removed', '[target:user:23]', '/users/23'],
    ['team_member_left', '[target:user:23]', '/users/23'],
    ['news_published', '[target:news:8]', '/news#news-8'],
    [
      'tournament_team_registered',
      '[target:tournament_team:17:9]',
      '/tournaments/9?section=information&highlightElem=tournament-team-17',
    ],
    ['tournament_team_unregistered', '[target:team:17]', '/teams/17'],
    [
      'tournament_team_disqualified',
      '[target:tournament_team:17:9]',
      '/tournaments/9?section=information&highlightElem=tournament-team-17',
    ],
    [
      'tournament_team_reactivated',
      '[target:tournament_team:17:9]',
      '/tournaments/9?section=information&highlightElem=tournament-team-17',
    ],
    [
      'tournament_round_started',
      '[target:round:31:9]',
      '/tournaments/9?section=rounds&highlightElem=tournament-round-31',
    ],
    [
      'tournament_round_submissions_closed',
      '[target:round:31:9]',
      '/tournaments/9?section=rounds&highlightElem=tournament-round-31',
    ],
    [
      'tournament_round_evaluated',
      '[target:round:31:9]',
      '/tournaments/9?section=rounds&highlightElem=tournament-round-31',
    ],
    [
      'tournament_finished',
      '[target:round:31:9]',
      '/tournaments/9?section=rounds&highlightElem=tournament-round-31',
    ],
    [
      'jury_assignment_received',
      '[target:submission:55]',
      '/evaluation?submission_id=55&highlightElem=jury-assignment-55',
    ],
  ])('routes %s to its exact event target', (event_type, message, expectedUrl) => {
    expect(getNotificationRedirectUrl({ event_type, message })).toBe(expectedUrl)
  })
})

describe('parseNotificationMessage', () => {
  it('hides the typed target marker while keeping readable entity links', () => {
    const parts = parseNotificationMessage(
      'Invitation accepted by [user:23:alex] for [team:12:Winners]. [target:user:23:12]',
    )

    expect(parts.map((part) => part.text).join('')).toBe('Invitation accepted by alex for Winners.')
    expect(parts.some((part) => part.text.includes('[target:'))).toBe(false)
  })
})
