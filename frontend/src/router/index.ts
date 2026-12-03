import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'
import NotFoundView from '@/features/not-found-page/NotFoundPage.vue'
import { authRoutes } from '@/features/auth/routes'
import { profileRoutes } from '@/features/profile/routes'
import { homeRoutes } from '@/features/home/routes'
import { adminRoutes } from '@/features/admin/routes'
import { teamsRoutes } from '@/features/teams/routes'
import { tournamentsRoutes } from '@/features/tournaments/routes'
import { newsRoutes } from '@/features/news/routes'
import { evaluationRoutes } from '@/features/evaluation/routes'
import { calendarRoutes } from '@/features/calendar/routes'
import { archiveRoutes } from '@/features/archive/routes'
import { hasAnyRole } from '@/shared/lib/permissions'
import { getSafeInternalRedirect } from '@/shared/lib/safeRedirect'
import type { UserRole } from '@/shared/types/user'

declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
    requiresGuest?: boolean
    roles?: UserRole[]
    fullscreen?: boolean
    title?: string
  }
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  scrollBehavior: (_to, _from, savedPosition) => savedPosition ?? { top: 0, left: 0 },
  routes: [
    ...homeRoutes,
    ...authRoutes,
    ...profileRoutes,
    ...adminRoutes,
    ...teamsRoutes,
    ...tournamentsRoutes,
    ...newsRoutes,
    ...evaluationRoutes,
    ...calendarRoutes,
    ...archiveRoutes,
    { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFoundView },
  ],
})

router.beforeEach(async (to) => {
  const store = useUserStore()
  await store.checkSession()

  const isAuthenticated = store.isAuthenticated
  const needsOnboarding = store.needsOnboarding

  if (isAuthenticated && needsOnboarding && to.path !== '/complete-profile') {
    return { path: '/complete-profile', query: { redirect: to.fullPath } }
  }

  if (isAuthenticated && !needsOnboarding && to.path === '/complete-profile') {
    return getSafeInternalRedirect(to.query.redirect)
  }

  if (to.meta.requiresAuth && !isAuthenticated) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }

  if (
    to.meta.requiresGuest &&
    isAuthenticated &&
    !to.path.startsWith('/activate/') &&
    !to.path.startsWith('/reset-password/')
  ) {
    return '/'
  }

  if (to.meta.roles?.length) {
    if (!isAuthenticated) return { path: '/login', query: { redirect: to.fullPath } }

    const profile = await store.ensureProfile()
    if (!profile) return { path: '/login', query: { redirect: to.fullPath } }
    if (!hasAnyRole(profile, to.meta.roles)) return '/'
  }
})

router.afterEach((to) => {
  const section = to.path.split('/').filter(Boolean)[0]
  const fallbackTitle = section
    ? section.replace(/-/g, ' ').replace(/\b\w/g, (letter) => letter.toUpperCase())
    : 'Home'
  const pageTitle = to.name === 'not-found' ? 'Page not found' : to.meta.title || fallbackTitle
  const title = `${pageTitle} · TournamentOS`

  document.title = title
})

export default router
