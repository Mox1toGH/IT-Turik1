export const adminRoutes = [
  {
    path: '/admin',
    component: () => import('./pages/AdminPage.vue'),
    meta: { requiresAuth: true, roles: ['admin'] },
  },
  {
    path: '/admin/role-codes',
    component: () => import('./pages/RoleCodesPage.vue'),
    meta: { requiresAuth: true, roles: ['admin'] },
  },
  {
    path: '/admin/statistics',
    component: () => import('./pages/AdminStatisticsPage.vue'),
    meta: { requiresAuth: true, roles: ['admin'] },
  },
  {
    path: '/admin/users',
    component: () => import('./pages/AdminUsersPage.vue'),
    meta: { requiresAuth: true, roles: ['admin'] },
  },
  {
    path: '/admin/teams',
    component: () => import('./pages/AdminTeamsPage.vue'),
    meta: { requiresAuth: true, roles: ['admin'] },
  },
]
