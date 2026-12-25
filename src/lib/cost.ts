import { bySlug, versionOf } from '../data/products'
import { SPECIES, type SpeciesId } from '../data/species'
import { fill, type Line } from './bag'
import { monthlyPrice } from './food'
import { measure, putRight, shoppingList, START } from './plan'

/** Bedding is refreshed every three weeks. */
const DAYS_BETWEEN_CHANGES = 21

/**
 * What the first month costs with things from this shop: a home in which everything is right,
 * food, something to chew, and a carrier for the way to the vet.
 */
export function firstMonth(species: SpeciesId) {
  const plan = putRight({ ...START, hamster: species, depth: 28 })
  const more: Line[] = [SPECIES[species].mix, 'apel-dal', 'tula-na', 'palki'].map((slug) => ({ slug, quantity: 1 }))
  const lines = fill([...shoppingList(plan), ...more])
  return { plan, lines, total: lines.reduce((sum, line) => sum + line.total, 0) }
}

/** And every month after that: food, a third of the bedding every three weeks, one filling of sand, twigs. */
export function everyMonth(species: SpeciesId) {
  const price = (slug: string) => versionOf(bySlug(slug)!).price
  const paper = (measure(firstMonth(species).plan).litresLater * 30) / DAYS_BETWEEN_CHANGES
  const parts = [
    { name: 'Dry food', price: monthlyPrice(price(SPECIES[species].mix), 1000, SPECIES[species]) },
    { name: `Bedding, about ${Math.round(paper)} litres`, price: Math.round((price('kagoj-60') / 60) * paper) },
    { name: 'Sand, one filling', price: Math.round(price('bali') / 3) },
    { name: 'Twigs to chew', price: price('apel-dal') },
  ]
  return { parts, total: parts.reduce((sum, part) => sum + part.price, 0) }
}
