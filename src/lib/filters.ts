import { products, versionOf, type Product } from '../data/products'
import { isRoom, ROOMS, type RoomId } from '../data/rooms'
import type { Choice } from '../data/species'
import { fitOf } from './fit'

export const SORTS = { room: 'Room by room', low: 'Price, low to high', high: 'Price, high to low', name: 'Name' }
export type Sort = keyof typeof SORTS

export interface Filters {
  q: string
  room: RoomId | ''
  /** Only what is right for the chosen hamster. */
  fits: boolean
  stock: boolean
  sort: Sort
}
export const NO_FILTERS: Filters = { q: '', room: '', fits: false, stock: false, sort: 'room' }

export function readFilters(params: URLSearchParams): Filters {
  const room = params.get('room')
  const sort = params.get('sort') as Sort
  return {
    q: params.get('q') ?? '',
    room: isRoom(room) ? room : '',
    fits: params.get('fits') === '1',
    stock: params.get('stock') === '1',
    sort: sort in SORTS ? sort : 'room',
  }
}

export function writeFilters({ q, room, fits, stock, sort }: Filters) {
  const params = new URLSearchParams()
  if (q.trim()) params.set('q', q.trim())
  if (room) params.set('room', room)
  if (fits) params.set('fits', '1')
  if (stock) params.set('stock', '1')
  if (sort !== 'room') params.set('sort', sort)
  return params
}

export const lowestPrice = (product: Product) => Math.min(product.price, ...(product.options?.values.map((v) => v.price ?? product.price) ?? []))
export const inStock = (product: Product) => (product.options?.values ?? [undefined]).some((v) => versionOf(product, v?.id).stock > 0)
/** The first version that is right for her, otherwise the first one. */
export const bestVersion = (product: Product, choice: Choice | null) => product.options?.values.find((v) => fitOf(product, versionOf(product, v.id), choice)?.level === 'right')?.id

/** Words people type for things that we call something else. */
const ALSO: Partial<Record<string, string>> = {
  uthan: 'cage enclosure', dalan: 'cage enclosure', jali: 'cage bars wire', kutir: 'cage aquarium terrarium hospital', palki: 'transport box travel vet', nikti: 'scales weight weigh', fota: 'drinking',
  bali: 'chinchilla', 'boro-bhoj': 'food seeds sunflower', 'chhoto-bhoj': 'food seeds', poka: 'food insects protein treat', kaun: 'food treat spray', bati: 'dish feeding', khoni: 'coconut soil dig box', kuchi: 'wood shavings',
}
const words = (p: Product) => [p.name, p.bn, p.means, p.what, ROOMS[p.room].name, ALSO[p.slug], ...(p.options?.values.map((v) => v.alone ?? v.label) ?? [])].join(' ').toLowerCase()

export function search(list: Product[], query: string) {
  const terms = query.toLowerCase().split(/\s+/).filter(Boolean)
  return list.filter((product) => terms.every((term) => words(product).includes(term.replace(/s$/, ''))))
}

export function find(filters: Filters, choice: Choice | null): Product[] {
  const list = search(products, filters.q).filter(
    (product) =>
      (!filters.room || product.room === filters.room) &&
      (!filters.stock || inStock(product)) &&
      (!filters.fits || (fitOf(product, versionOf(product, bestVersion(product, choice)), choice)?.level ?? 'right') === 'right'),
  )
  if (filters.sort === 'low') return [...list].sort((a, b) => lowestPrice(a) - lowestPrice(b))
  if (filters.sort === 'high') return [...list].sort((a, b) => b.price - a.price)
  if (filters.sort === 'name') return [...list].sort((a, b) => a.name.localeCompare(b.name))
  return list
}
