import { bySlug, products, versionOf, type Product } from '../data/products'
import { FLOOR, isSpecies, SPECIES, type Species, type SpeciesId } from '../data/species'
import type { Line } from './bag'
import { fitFor } from './fit'

/** Everything a visitor can choose in the home builder. */
export interface Plan {
  hamster: SpeciesId
  home: string
  bedding: string
  /** How deep she can dig, in cm. */
  depth: number
  /** Slug, or slug:option. Empty: nothing chosen. */
  wheel: string
  /** The wheel stands on the platform. */
  stand: boolean
  hide: string
  sand: boolean
  water: string
  tunnel: string
}

export const HOMES = ['uthan', 'dalan', 'jali', 'kutir']
export const BEDDINGS = ['kagoj-60', 'mishal', 'shon', 'kuchi']
export const WHEELS = ['chakka-20', 'nirob:21', 'nirob:30', 'chakka-30']
export const HIDES = ['panch-kamra:7', 'matir-ghor', 'narkel', 'ghasher-basa']
export const WATERS = ['fota', 'pukur']
export const TUNNELS = ['nol', 'chhal']
export const MIN_DEPTH = 4

/** The way many homes look on the first day. The page helps to put it right. */
export const START: Plan = { hamster: 'syrian', home: 'uthan', bedding: 'kagoj-60', depth: 10, wheel: 'chakka-20', stand: false, hide: '', sand: false, water: 'fota', tunnel: '' }

export function pick(id: string) {
  const [slug = '', option] = id.split(':')
  const product = bySlug(slug)
  return product && { product, version: versionOf(product, option), line: { slug, ...(product.options && { option: versionOf(product, option).option?.id }) } }
}

/** What some things cost together. */
export const priceOf = (...ids: string[]) => ids.reduce((sum, id) => sum + (pick(id)?.version.price ?? 0), 0)

export const homeOf = (plan: Plan) => (bySlug(plan.home) ?? products[0]) as Product & { home: NonNullable<Product['home']> }
export const maxDepth = (plan: Plan) => homeOf(plan).home.bedding

/** Air between the wheel and the lid, so that it turns freely. */
const AIR = 1
/** Part of the floor that is her digging side. The wheel stands on the rest. */
export const DIG_SHARE = 0.55
/** When you clean, you keep most of the old, clean bedding. We count on a third being new. */
export const NEW_SHARE = 1 / 3

export function measure(plan: Plan) {
  const { floor, height } = homeOf(plan).home
  const [width, depth] = floor
  const wheel = pick(plan.wheel)
  const wheelHeight = wheel ? wheel.version.size[2] : 0
  const platform = bySlug('piri')!.size[2]
  const deep = Math.min(plan.depth, maxDepth(plan))
  /** How high the bedding may lie where the wheel stands. */
  const limit = !wheel ? deep : plan.stand ? platform : height - wheelHeight - AIR
  const low = Math.max(0, Math.min(deep, limit))
  /** Where the feet of the wheel are, measured from the floor. */
  const foot = plan.stand ? platform : low
  const air = height - foot - wheelHeight
  const litres = Math.round((width * depth * (DIG_SHARE * deep + (1 - DIG_SHARE) * low)) / 1000)
  return { width, depth, height, deep, low, limit, foot, air, wheelHeight, turns: !wheel || (limit >= 0 && air >= AIR), litres, litresLater: Math.round(litres * NEW_SHARE) }
}

/** Whole sacks for some litres. Paper comes in two sizes, so a small rest takes the small sack. */
export function sacksFor(bedding: string, litres: number): Line[] {
  const size = bySlug(bedding)?.bedding?.litres ?? 60
  if (bedding === 'kagoj-60') {
    const rest = litres % 60
    const large = Math.floor(litres / 60) + (rest > 30 ? 1 : 0)
    return [
      { slug: 'kagoj-60', quantity: large },
      { slug: 'kagoj-30', quantity: rest > 0 && rest <= 30 ? 1 : 0 },
    ].filter((line) => line.quantity > 0)
  }
  return [{ slug: bedding, quantity: Math.ceil(litres / size) }]
}

export type State = 'good' | 'nearly' | 'bad'
export interface Check {
  id: 'floor' | 'bars' | 'depth' | 'wheel' | 'lid' | 'hide' | 'sand' | 'water'
  state: State
  text: string
  /** What to do about it, for the list of missing things. */
  todo?: string
}

export function check(plan: Plan): Check[] {
  const her = SPECIES[plan.hamster]
  const home = homeOf(plan)
  const m = measure(plan)
  const checks: Check[] = []
  const say = (id: Check['id'], state: State, text: string, todo?: string) => checks.push({ id, state, text, ...(todo && { todo }) })

  if (m.width < FLOOR.w || m.depth < FLOOR.d) say('floor', 'bad', `The floor is ${m.width} x ${m.depth} cm. That is a hospital bed, not a home.`, `A home with a floor of ${FLOOR.w} x ${FLOOR.d} cm or more`)
  else say('floor', 'good', `The floor is ${m.width} x ${m.depth} cm. ${m.width > FLOOR.w ? 'More than she must have.' : 'That is the least she needs.'}`)

  if (home.home.bars && home.home.bars > her.bars) say('bars', 'bad', `She fits through the bars: the gaps are ${home.home.bars * 10} mm, and ${her.bars * 10} mm is the most for ${her.one}.`, 'A home without wide bars')

  if (m.deep >= 25) say('depth', 'good', `${m.deep} cm of bedding. Deep enough for a real burrow.`)
  else if (maxDepth(plan) < 25) say('depth', m.deep >= 15 ? 'nearly' : 'bad', `This home holds ${maxDepth(plan)} cm of bedding. She can hide in it, but not dig a burrow.`, m.deep >= 15 ? 'A deeper home, or a dig box beside the wheel' : `Bedding up to the rim, ${maxDepth(plan)} cm`)
  else if (m.deep >= 15) say('depth', 'nearly', `${m.deep} cm of bedding. Enough to hide, not enough to dig.`, '25 cm of bedding on her digging side')
  else say('depth', 'bad', `${m.deep} cm of bedding. Her tunnels fall in.`, '25 cm of bedding on her digging side')

  const wheel = pick(plan.wheel)
  if (!wheel) say('wheel', 'bad', 'No wheel. She runs for hours every night, with or without one.', `A wheel of ${her.wheel} cm or more`)
  else {
    const fit = fitFor(wheel.product, wheel.version, her)
    say('wheel', fit.level === 'wrong' ? 'bad' : 'good', fit.level === 'wrong' ? `The wheel is ${wheel.version.wheel} cm. She needs ${her.wheel} cm, or her back bends.` : `A wheel of ${wheel.version.wheel} cm. Her back stays straight.`, fit.level === 'wrong' ? `A wheel of ${her.wheel} cm or more` : undefined)
    if (!m.turns) say('lid', 'bad', `The wheel hits the lid. It is ${Math.ceil(AIR - m.air)} cm too high.`, plan.stand ? 'The wheel without the platform' : 'A home with a higher lid')
    else if (!plan.stand && m.low < 5 && m.deep > m.low) say('lid', 'nearly', `The wheel turns, but only ${m.low} cm of bedding fit under it.`, 'A higher home for this wheel')
    else say('lid', 'good', m.deep > m.low ? `The wheel turns under the lid. On its side the bedding ends at ${m.low} cm.` : `The wheel turns under the lid, with ${Math.floor(m.air)} cm of air.`)
  }

  const hide = pick(plan.hide)
  if (!hide) say('hide', 'bad', 'No place to sleep. She wants a dark room with a small door.', 'A house or a nest')
  else if (fitFor(hide.product, hide.version, her).level === 'wrong') say('hide', 'bad', `The door is ${hide.version.door} cm wide. With full cheeks she needs ${her.door} cm.`, `A house with a door of ${her.door} cm`)
  else say('hide', 'good', 'A dark place to sleep.')

  if (plan.sand) say('sand', 'good', 'A sand bath, to clean her coat.')
  else say('sand', 'bad', 'No sand bath. Sand is how she washes.', 'A sand bath')

  if (plan.water) say('water', 'good', plan.water === 'pukur' ? 'A water dish. Fresh every day.' : 'A water bottle. Fresh every day.')
  else say('water', 'bad', 'No water.', 'Water')

  return checks
}

export const missing = (plan: Plan) => check(plan).filter((c) => c.state !== 'good')
export const isRight = (plan: Plan) => missing(plan).length === 0

/** Everything in the drawing as bag lines, sand and sacks of bedding included. */
export function shoppingList(plan: Plan): Line[] {
  const one = (id: string): Line[] => {
    const found = pick(id)
    return found ? [{ ...found.line, quantity: 1 }] : []
  }
  return [
    ...one(plan.home),
    ...sacksFor(plan.bedding, measure(plan).litres),
    ...one(plan.wheel),
    ...(plan.stand && plan.wheel ? one('piri') : []),
    ...one(plan.hide),
    ...(plan.sand ? [...one('bali-snan'), ...one('bali')] : []),
    ...one(plan.water),
    ...one(plan.tunnel),
  ]
}

/** A home in which everything is right, starting from the one on the table. */
export function putRight(plan: Plan): Plan {
  const her: Species = SPECIES[plan.hamster]
  const keepHome = HOMES.includes(plan.home) && fitFor(homeOf(plan), versionOf(homeOf(plan)), her).level === 'right'
  const fine = (id: string) => {
    const found = pick(id)
    return !!found && fitFor(found.product, found.version, her).level !== 'wrong'
  }
  const next: Plan = {
    ...plan,
    home: keepHome ? plan.home : 'uthan',
    wheel: fine(plan.wheel) ? plan.wheel : her.wheel > 20 ? 'chakka-30' : 'chakka-20',
    hide: fine(plan.hide) ? plan.hide : 'panch-kamra:7',
    sand: true,
    water: plan.water || 'fota',
    tunnel: plan.tunnel || 'nol',
  }
  next.depth = Math.max(plan.depth, Math.min(28, maxDepth(next)))
  if (!measure(next).turns) next.stand = false
  return next
}

// ---------------------------------------------------------------- the link

const LISTS = { home: HOMES, bedding: BEDDINGS, wheel: WHEELS, hide: HIDES, water: WATERS, tunnel: TUNNELS } as const

export function writePlan(plan: Plan) {
  const params = new URLSearchParams({ for: plan.hamster, home: plan.home, bedding: plan.bedding, cm: String(plan.depth) })
  if (plan.wheel) params.set('wheel', plan.wheel)
  if (plan.stand) params.set('stand', '1')
  if (plan.hide) params.set('hide', plan.hide)
  if (plan.sand) params.set('sand', '1')
  if (plan.water) params.set('water', plan.water)
  if (plan.tunnel) params.set('tunnel', plan.tunnel)
  return params
}

/** Reads a shared link. Anything unknown is left out, so an old or edited link still opens. */
export function readPlan(params: URLSearchParams, hamster: SpeciesId = START.hamster): Plan {
  if (!params.has('home')) return { ...START, hamster }
  const of = (key: keyof typeof LISTS, otherwise: string) => {
    const value = params.get(key) ?? ''
    return LISTS[key].includes(value) ? value : otherwise
  }
  const wanted = params.get('for')
  const plan: Plan = {
    hamster: isSpecies(wanted) ? wanted : hamster,
    home: of('home', START.home),
    bedding: of('bedding', START.bedding),
    depth: START.depth,
    wheel: of('wheel', ''),
    stand: params.get('stand') === '1',
    hide: of('hide', ''),
    sand: params.get('sand') === '1',
    water: of('water', ''),
    tunnel: of('tunnel', ''),
  }
  const depth = Math.round(Number(params.get('cm')))
  plan.depth = Number.isFinite(depth) ? Math.min(maxDepth(plan), Math.max(MIN_DEPTH, depth)) : START.depth
  return plan
}
