export const authRoutes = [
  {
    path: '/login',
    component: () => import('./pages/LoginPage.vue'),
    meta: { requiresGuest: true, title: 'Sign in' },
  },
  {
    path: '/register',
    component: () => import('./pages/RegisterPage.vue'),
    meta: { requiresGuest: true, title: 'Create account' },
  },
  {
    path: '/forgot-password',
    component: () => import('./pages/ForgotPasswordPage.vue'),
    meta: { title: 'Forgot password' },
  },
  {
    path: '/reset-password/:uid/:token',
    component: () => import('./pages/ResetPasswordPage.vue'),
    meta: { requiresGuest: true, title: 'Reset password' },
  },
]
