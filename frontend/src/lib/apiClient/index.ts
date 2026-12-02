import { installApiInterceptors } from './interceptors'

installApiInterceptors()

export { AXIOS_INSTANCE } from './config'
export { customInstance, resetCsrfToken } from './helpers'
export type { ErrorType, BodyType } from './helpers'
