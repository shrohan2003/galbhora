import type { Species } from '../data/species'

/** How many days some dry food lasts: the shortest and the longest time. */
export function daysFor(grams: number, species: Species): [number, number] {
  const [least, most] = species.grams
  return [Math.floor(grams / most), Math.floor(grams / least)]
}

/** "100 days" or "125 to 200 days" */
export const daysText = ([from, to]: [number, number]) => (from === to ? `${from} ${from === 1 ? 'day' : 'days'}` : `${from} to ${to} days`)

export const gramsText = ([least, most]: [number, number]) => (least === most ? `about ${least} g` : `${least} to ${most} g`)

/** The day on which the food can run out. */
export function runsOut(from: Date, days: number) {
  const date = new Date(from)
  date.setDate(date.getDate() + days)
  return date
}

/** What dry food costs in a month of 30 days, at the larger amount. */
export const monthlyPrice = (price: number, grams: number, species: Species) => Math.round((price / grams) * species.grams[1] * 30)
