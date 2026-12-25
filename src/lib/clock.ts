import { useEffect, useState } from 'react'
import { useHydrated } from './persisted'

/** Hamsters wake up in the evening and go to bed around sunrise. The script in index.html uses the same hours. */
export const WAKES = 19
export const SLEEPS = 6

export const isAwake = (hour: number) => hour >= WAKES || hour < SLEEPS

export const clock = (date: Date) => `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`

/** How far the moon or the sun has come: 0 where it rises, 1 where it sets. */
export const wayOf = (date: Date) => ((date.getHours() + date.getMinutes() / 60 + 6) % 12) / 12

/** The visitor's time, renewed every half minute. undefined on the server, which has no idea what time it is for you. */
export function useNow(): Date | undefined {
  const hydrated = useHydrated()
  const [now, setNow] = useState(() => new Date())
  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), 30_000)
    return () => clearInterval(timer)
  }, [])
  return hydrated ? now : undefined
}

/** Moves the moon or the sun along and puts the hamster to bed while a page stays open. */
export function useSky() {
  const now = useNow()
  useEffect(() => {
    if (!now) return
    const html = document.documentElement
    html.dataset.awake = isAwake(now.getHours()) ? 'yes' : 'no'
    html.style.setProperty('--way', wayOf(now).toFixed(3))
    html.style.setProperty('--height', Math.sin(Math.PI * wayOf(now)).toFixed(3))
  }, [now])
}
