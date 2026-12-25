import { useSyncExternalStore } from 'react'

/** Night is the default. A saved choice is applied before the first paint by the small script in index.html. */
export type Mode = 'night' | 'day'

export const MODE_KEY = 'galbhora-mode'
const BAR: Record<Mode, string> = { night: '#0c1029', day: '#6fc0e4' }
const listeners = new Set<() => void>()

const read = (): Mode => (document.documentElement.dataset.mode === 'day' ? 'day' : 'night')

export function setMode(mode: Mode) {
  const change = () => {
    document.documentElement.dataset.mode = mode
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', BAR[mode])
    listeners.forEach((listener) => listener())
  }
  try {
    localStorage.setItem(MODE_KEY, mode)
  } catch {
    // Private browsing: the choice lasts for this visit.
  }
  const still = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
  // The burrow fades from one light to the other. The sky is left out of that (see layout.css): there the moon really goes down.
  if ('startViewTransition' in document && !still) document.startViewTransition(change)
  else change()
}

const subscribe = (listener: () => void) => {
  listeners.add(listener)
  return () => {
    listeners.delete(listener)
  }
}

export const useMode = () => useSyncExternalStore(subscribe, read, (): Mode => 'night')
