import { getTeam } from '@/api/teams/teams'
import { notFoundLocation } from '@/router/notFound'
import type { RouteLocationNormalized } from 'vue-router'

const parsePositiveId = (rawId: unknown): number | null => {
  const value = Number(rawId)
  if (!Number.isInteger(value) || value <= 0) return null
  return value
}

const ensureTeamExists = async (rawId: unknown, to: RouteLocationNormalized) => {
  const id = parsePositiveId(rawId)
  if (!id) return notFoundLocation(to)

  try {
    await getTeam(id)
    return true
  } catch {
    return notFoundLocation(to)
  }
}

export const teamsRoutes = [
  {
    path: '/teams',
    component: () => import('./pages/TeamsListPage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/teams/create',
    component: () => import('./pages/TeamCreatePage.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/teams/:id/edit',
    component: () => import('./pages/TeamEditPage.vue'),
    meta: { requiresAuth: true },
    beforeEnter: (to: RouteLocationNormalized) => ensureTeamExists(to.params.id, to),
  },
  {
    path: '/teams/:id',
    component: () => import('./pages/TeamDetailPage.vue'),
    meta: { requiresAuth: true },
    beforeEnter: (to: RouteLocationNormalized) => ensureTeamExists(to.params.id, to),
  },
]
