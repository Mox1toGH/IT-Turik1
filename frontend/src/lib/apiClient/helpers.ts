import Axios, { AxiosError, type AxiosRequestConfig } from 'axios'
import { API_BASE, AXIOS_INSTANCE } from './config'

function containsFile(data: unknown): boolean {
  if (data instanceof File || data instanceof Blob) return true
  if (Array.isArray(data)) return data.some(containsFile)
  if (data && typeof data === 'object') {
    return Object.values(data).some(containsFile)
  }
  return false
}

function toFormData(data: Record<string, unknown>): FormData {
  const formData = new FormData()

  for (const [key, value] of Object.entries(data)) {
    if (value === undefined || value === null) continue

    if (Array.isArray(value)) {
      value.forEach((item) =>
        formData.append(key, item instanceof File || item instanceof Blob ? item : String(item)),
      )
      continue
    }

    formData.append(key, value instanceof File || value instanceof Blob ? value : String(value))
  }

  return formData
}

function toApiPath(url: string | undefined): string | undefined {
  if (!url?.startsWith('http://') && !url?.startsWith('https://')) return url

  const parsedUrl = new URL(url)
  return `${parsedUrl.pathname}${parsedUrl.search}`
}

let csrfToken: string | null = null
let csrfRequest: Promise<string> | null = null

/** Drop the cached CSRF token, e.g. after logout deletes the CSRF cookie. */
export function resetCsrfToken() {
  csrfToken = null
}

export async function getCsrfToken(): Promise<string> {
  if (csrfToken) return csrfToken
  if (!csrfRequest) {
    csrfRequest = Axios.get<{ csrf_token: string }>(`${API_BASE}/api/accounts/csrf`, {
      withCredentials: true,
      headers: { Accept: 'application/json' },
    })
      .then(({ data }) => {
        csrfToken = data.csrf_token
        return csrfToken
      })
      .finally(() => {
        csrfRequest = null
      })
  }
  return csrfRequest
}

export const customInstance = <T>(
  config: AxiosRequestConfig,
  options?: AxiosRequestConfig,
): Promise<T> => {
  const finalConfig = {
    ...config,
    ...options,
    url: toApiPath(options?.url ?? config.url),
  }

  if (
    finalConfig.data instanceof FormData ||
    (finalConfig.data && containsFile(finalConfig.data))
  ) {
    if (!(finalConfig.data instanceof FormData)) {
      finalConfig.data = toFormData(finalConfig.data as Record<string, unknown>)
    }

    finalConfig.headers = {
      ...finalConfig.headers,
      'Content-Type': 'multipart/form-data',
    }
  }

  return AXIOS_INSTANCE(finalConfig).then(({ data }) => data)
}

export type ErrorType<Error> = Error & { _axiosError: AxiosError }
export type BodyType<BodyData> = BodyData
