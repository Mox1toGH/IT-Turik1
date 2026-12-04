import { type InternalAxiosRequestConfig, isAxiosError } from 'axios'
import { refreshToken } from '@/api/accounts/accounts'
import { useUserStore } from '@/stores/user'
import router from '@/router'
import { AXIOS_AUTH_INSTANCE, AXIOS_INSTANCE } from './config'
import { getCsrfToken } from './helpers'

const SAFE_METHODS = new Set(['get', 'head', 'options', 'trace'])
let refreshRequest: Promise<void> | null = null

function refreshSession(): Promise<void> {
  if (!refreshRequest) {
    refreshRequest = refreshToken({})
      .then(() => undefined)
      .finally(() => {
        refreshRequest = null
      })
  }
  return refreshRequest
}

const addCsrfHeader = async (config: InternalAxiosRequestConfig) => {
  config.withCredentials = true
  if (!SAFE_METHODS.has((config.method ?? 'get').toLowerCase())) {
    config.headers.set('X-CSRFToken', await getCsrfToken())
  }
  return config
}

function clearSessionAndRedirect() {
  useUserStore().clearSession()
  if (router.currentRoute.value.meta.requiresAuth) {
    router.push('/login')
  }
}

export function installApiInterceptors() {
  AXIOS_INSTANCE.interceptors.request.use(addCsrfHeader)
  AXIOS_AUTH_INSTANCE.interceptors.request.use(addCsrfHeader)

  AXIOS_INSTANCE.interceptors.response.use(
    (response) => response,
    async (error) => {
      const original = error.config
      let responseError = error
      const isRefreshRequest = original?.url?.includes('/api/accounts/token/refresh')
      const isLoginRequest =
        original?.url?.includes('/api/accounts/login') ||
        original?.url?.includes('/api/accounts/google-login')

      if (error.response?.status === 401 && !isLoginRequest) {
        if (original && !isRefreshRequest) {
          try {
            await refreshSession()
            return await AXIOS_AUTH_INSTANCE(original)
          } catch (authError) {
            // Refresh or retry failed; don't retry through this interceptor.
            responseError = authError
          }
        }

        clearSessionAndRedirect()
      }

      if (isAxiosError(responseError)) {
        if (responseError.response?.data) {
          const data = responseError.response.data
          return Promise.reject({
            ...(typeof data === 'object' && data !== null && !Array.isArray(data)
              ? data
              : { message: String(data) }),
            _axiosError: responseError,
          })
        }
        if (responseError.request) {
          return Promise.reject({
            code: 'network_error',
            message: 'Network error. Try again',
            details: null,
            _axiosError: responseError,
          })
        }
      }

      return Promise.reject(responseError)
    },
  )
}
