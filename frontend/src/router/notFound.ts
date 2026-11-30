import type { RouteLocationNormalized, RouteLocationRaw } from 'vue-router'

/** Redirect to the catch-all page while keeping the requested URL visible. */
export function notFoundLocation(to: RouteLocationNormalized): RouteLocationRaw {
  return {
    name: 'not-found',
    params: { pathMatch: to.path.substring(1).split('/') },
    query: to.query,
    hash: to.hash,
  }
}
