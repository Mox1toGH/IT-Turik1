import { getTournament, getTournamentArchive } from '@/api/tournaments/tournaments'
import { notFoundLocation } from '@/router/notFound'
import type { RouteLocationNormalized } from 'vue-router'

const parsePositiveId = (rawId: unknown): number | null => {
  const value = Number(rawId)
  if (!Number.isInteger(value) || value <= 0) return null
  return value
}

const ensureTournamentExists = async (rawId: unknown, to: RouteLocationNormalized) => {
  const id = parsePositiveId(rawId)
  if (!id) return notFoundLocation(to)

  try {
    await getTournament(id)
    return true
  } catch {
    return notFoundLocation(to)
  }
}

const ensureTournamentArchiveExists = async (rawId: unknown, to: RouteLocationNormalized) => {
  const id = parsePositiveId(rawId)
  if (!id) return notFoundLocation(to)

  try {
    await getTournamentArchive(id)
    return true
  } catch {
    return notFoundLocation(to)
  }
}

export const tournamentsRoutes = [
  {
    path: '/organizer',
    component: () => import('./pages/OrganizerWorkspacePage.vue'),
    meta: { requiresAuth: true, roles: ['admin', 'organizer'], title: 'Organizer workspace' },
  },
  {
    path: '/tournaments/create',
    component: () => import('./pages/TournamentCreatePage.vue'),
    meta: { requiresAuth: true, roles: ['admin', 'organizer'], title: 'Create tournament' },
  },
  {
    path: '/tournaments/:id/edit',
    component: () => import('./pages/TournamentEditPage.vue'),
    meta: { requiresAuth: true, roles: ['admin', 'organizer'], title: 'Edit tournament' },
    beforeEnter: (to: RouteLocationNormalized) => ensureTournamentExists(to.params.id, to),
  },
  {
    path: '/tournaments',
    component: () => import('./pages/TournamentsListPage.vue'),
    meta: { requiresAuth: true, title: 'Tournaments' },
  },
  {
    path: '/tournaments/archive',
    component: () => import('./pages/TournamentArchivePage.vue'),
    meta: { requiresAuth: true, title: 'Tournament archive' },
  },
  {
    path: '/tournaments/archive/:id',
    component: () => import('./pages/TournamentArchiveDetailPage.vue'),
    meta: { requiresAuth: true, title: 'Archived tournament' },
    beforeEnter: (to: RouteLocationNormalized) => ensureTournamentArchiveExists(to.params.id, to),
  },
  {
    path: '/tournaments/:id',
    component: () => import('./pages/TournamentPage.vue'),
    meta: { requiresAuth: true, title: 'Tournament' },
    beforeEnter: (to: RouteLocationNormalized) => ensureTournamentExists(to.params.id, to),
  },
]
