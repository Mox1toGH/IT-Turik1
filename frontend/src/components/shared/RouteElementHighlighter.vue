<script setup lang="ts">
import { nextTick, onBeforeUnmount, watch } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

let generation = 0
let cancelWaiting: (() => void) | undefined
let clearHighlight: (() => void) | undefined

function queryString(value: unknown): string | undefined {
  if (typeof value === 'string') return value
  if (Array.isArray(value) && typeof value[0] === 'string') return value[0]
  return undefined
}

function findTarget(path: string, id: string): HTMLElement | null {
  const target = document.getElementById(id)
  if (!(target instanceof HTMLElement)) return null

  const page = target.closest<HTMLElement>('[data-route-path]')
  if (page && page.dataset.routePath !== path) return null
  return target
}

function waitForTarget(path: string, id: string): Promise<HTMLElement | null> {
  return new Promise((resolve) => {
    let finished = false
    const observer = new MutationObserver(check)
    const timeout = window.setTimeout(() => finish(null), 8000)

    function finish(target: HTMLElement | null) {
      if (finished) return
      finished = true
      window.clearTimeout(timeout)
      observer.disconnect()
      if (cancelWaiting === cancel) cancelWaiting = undefined
      resolve(target)
    }

    function check() {
      const target = findTarget(path, id)
      if (target) finish(target)
    }

    function cancel() {
      finish(null)
    }

    cancelWaiting = cancel
    observer.observe(document.body, { childList: true, subtree: true })
    check()
  })
}

function highlight(target: HTMLElement) {
  const overlay = document.createElement('span')
  overlay.className = 'route-element-highlight-overlay'
  overlay.setAttribute('aria-hidden', 'true')

  const previousPosition = target.style.position
  if (getComputedStyle(target).position === 'static') {
    target.style.position = 'relative'
  }

  let timer = 0
  const cleanup = () => {
    window.clearTimeout(timer)
    overlay.remove()
    if (target.style.position === 'relative') {
      target.style.position = previousPosition
    }
    if (clearHighlight === cleanup) clearHighlight = undefined
  }

  overlay.addEventListener('animationend', cleanup, { once: true })
  target.append(overlay)
  timer = window.setTimeout(cleanup, 1800)
  clearHighlight = cleanup
}

watch(
  () => [route.path, route.query.hilhilghElem, route.query.highlightElem] as const,
  async ([path, misspelledId, id]) => {
    const currentGeneration = ++generation
    cancelWaiting?.()
    cancelWaiting = undefined
    clearHighlight?.()

    const targetId = queryString(misspelledId) ?? queryString(id)
    if (!targetId) return

    await nextTick()
    if (currentGeneration !== generation) return

    const target = await waitForTarget(path, targetId)
    if (!target || currentGeneration !== generation) return

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    target.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth', block: 'center' })
    highlight(target)
  },
  { immediate: true, flush: 'post' },
)

onBeforeUnmount(() => {
  generation += 1
  cancelWaiting?.()
  clearHighlight?.()
})
</script>

<style>
.route-element-highlight-overlay {
  position: absolute;
  z-index: 2147483647;
  inset: 0;
  display: block;
  border-radius: inherit;
  background: color-mix(in srgb, var(--primary) 20%, transparent);
  opacity: 0;
  pointer-events: none;
  animation: route-element-highlight 1.6s ease-out forwards;
}

@keyframes route-element-highlight {
  12%,
  68% {
    opacity: 1;
  }

  100% {
    opacity: 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  .route-element-highlight-overlay {
    animation-duration: 0.7s;
  }
}
</style>
