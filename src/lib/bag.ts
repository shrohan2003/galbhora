import { bySlug, versionOf, type Product } from '../data/products'
import { createPersisted } from './persisted'

export interface Line {
  slug: string
  option?: string
  quantity: number
}
export type Wanted = Pick<Line, 'slug' | 'option'>

export const DELIVERY = {
  dhaka: { name: 'Dhaka', time: 'Tomorrow or the day after', price: 80, van: 500, freeFrom: 5000 },
  outside: { name: 'Outside Dhaka', time: '3 to 5 days', price: 150, van: 1500, freeFrom: 10000 },
}
export type Zone = keyof typeof DELIVERY

const isRecord = (value: unknown): value is Record<string, unknown> => typeof value === 'object' && value !== null
export const sameLine = (a: Wanted, b: Wanted) => a.slug === b.slug && a.option === b.option

/** A product with options always carries one of them, a product without never does. */
const clean = (product: Product, option?: string): Wanted => ({ slug: product.slug, ...(product.options && { option: versionOf(product, option).option?.id }) })

export const quantityOf = (lines: Line[], wanted: Wanted) => {
  const product = bySlug(wanted.slug)
  return product ? (lines.find((line) => sameLine(line, clean(product, wanted.option)))?.quantity ?? 0) : 0
}

/** Sets how many of one version are in the bag. Never more than there are, and 0 takes it out. */
export function setQuantity(lines: Line[], wanted: Wanted, quantity: number): Line[] {
  const product = bySlug(wanted.slug)
  if (!product) return lines
  const line = clean(product, wanted.option)
  const next = Math.min(versionOf(product, line.option).stock, Math.floor(quantity))
  if (!(next > 0)) return lines.filter((l) => !sameLine(l, line))
  return lines.some((l) => sameLine(l, line)) ? lines.map((l) => (sameLine(l, line) ? { ...l, quantity: next } : l)) : [...lines, { ...line, quantity: next }]
}
export const addToBag = (lines: Line[], wanted: Wanted, quantity = 1) => setQuantity(lines, wanted, quantityOf(lines, wanted) + quantity)

/** Rebuilds the bag line by line, because products and stock can change between visits. */
export function parseBag(saved: unknown): Line[] {
  if (!Array.isArray(saved)) return []
  return saved.reduce<Line[]>((lines, line) => {
    if (!isRecord(line) || typeof line.slug !== 'string' || typeof line.quantity !== 'number') return lines
    return addToBag(lines, { slug: line.slug, option: typeof line.option === 'string' ? line.option : undefined }, line.quantity)
  }, [])
}

export const fill = (lines: Line[]) =>
  lines.flatMap((line) => {
    const product = bySlug(line.slug)
    if (!product) return []
    const version = versionOf(product, line.option)
    return [{ ...line, product, version, total: version.price * line.quantity }]
  })

export const pieces = (lines: Line[]) => lines.reduce((sum, line) => sum + line.quantity, 0)

/** How full the cheeks are, from 0 (empty) to 5 (nothing more fits). */
export const cheekStep = (count: number) => [1, 2, 4, 7, 11].filter((from) => count >= from).length
export const CHEEK_WORDS = ['Cheeks empty.', 'One thing in her cheeks.', 'A small snack.', 'Nicely filled.', 'She can hardly see over them.', 'Nothing more fits. She tries anyway.'] as const

export function totals(lines: Line[], zone: Zone = 'dhaka') {
  const filled = fill(lines)
  const subtotal = filled.reduce((sum, line) => sum + line.total, 0)
  // Homes travel by van. Everything else goes with a courier and is free from a certain sum.
  const van = filled.some((line) => line.product.home)
  const { price, van: vanPrice, freeFrom } = DELIVERY[zone]
  const delivery = subtotal === 0 ? 0 : van ? vanPrice : subtotal >= freeFrom ? 0 : price
  return { subtotal, delivery, van, total: subtotal + delivery, untilFree: van || subtotal === 0 ? 0 : Math.max(0, freeFrom - subtotal) }
}

export const parseSlugs = (saved: unknown) => (Array.isArray(saved) ? [...new Set(saved.filter((s): s is string => typeof s === 'string' && !!bySlug(s)))] : [])
export const toggle = (list: string[], slug: string) => (list.includes(slug) ? list.filter((s) => s !== slug) : [...list, slug])

const store = createPersisted<Line[]>('galbhora.bag', [], parseBag)
export const bag = {
  ...store,
  set(lines: Line[]) {
    store.set(lines)
    // The bag button is drawn from this before React has started, see index.html.
    document.documentElement.dataset.cheeks = String(cheekStep(pieces(lines)))
  },
}
export const saved = createPersisted<string[]>('galbhora.saved', [], parseSlugs)
