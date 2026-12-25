import { existsSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import pictures from '../data/pictures.json'
import { bySlug, nameOf, products, versionOf } from '../data/products'
import { SPECIES, SPECIES_IDS, speciesList } from '../data/species'
import { addToBag, cheekStep, parseBag, pieces, setQuantity, totals, type Line } from '../lib/bag'
import { boxOf, GOODS_WIDTHS, widthOf } from '../lib/art'
import { isAwake } from '../lib/clock'
import { everyMonth, firstMonth } from '../lib/cost'
import { find, NO_FILTERS, readFilters, search, writeFilters } from '../lib/filters'
import { fitFor, fitOf, guestFor } from '../lib/fit'
import { daysFor, daysText, monthlyPrice } from '../lib/food'
import { BEDDINGS, check, homeOf, HOMES, isRight, measure, missing, putRight, readPlan, sacksFor, shoppingList, START, WHEELS, writePlan, type Plan } from '../lib/plan'
import { lengthOf, lineUp, pair, stage } from '../lib/scale'
import { keep } from '../lib/units'

const level = (slug: string, species: keyof typeof SPECIES, option?: string) => {
  const product = bySlug(slug)!
  return fitFor(product, versionOf(product, option), SPECIES[species]).level
}

describe('the shop itself', () => {
  it('has at least 28 products with prices, sizes and texts', () => {
    expect(products.length).toBeGreaterThanOrEqual(28)
    expect(new Set(products.map((p) => p.slug)).size).toBe(products.length)
    for (const p of products) {
      expect(p.price, p.slug).toBeGreaterThan(0)
      expect(p.text.length, p.slug).toBeGreaterThan(60)
      expect(p.facts.length, p.slug).toBeGreaterThanOrEqual(2)
      expect(Math.min(...p.size), p.slug).toBeGreaterThan(0)
    }
  })
  it('uses no long dashes and no straight quotes in its texts', () => {
    const texts = JSON.stringify([products, SPECIES])
    expect(texts).not.toMatch(/[—–]/)
    expect(texts).not.toMatch(/\w'\w/)
  })
  it('shows three other things that go with every product', () => {
    for (const p of products) {
      const others = new Set(p.with.filter((slug) => slug !== p.slug && bySlug(slug)))
      expect([p.slug, others.size]).toEqual([p.slug, 3])
    }
  })
})

describe('fit rules', () => {
  // Every species against every product that has a rule of its own.
  const table: Record<string, [slug: string, option: string | undefined, right: string[], careful: string[]]> = {
    'wheel 30': ['chakka-30', undefined, ['syrian', 'campbell', 'winter-white', 'roborovski', 'chinese'], []],
    'wheel 28': ['chakka-28', undefined, ['campbell', 'winter-white', 'roborovski'], []],
    'wheel 20': ['chakka-20', undefined, ['campbell', 'winter-white', 'roborovski'], []],
    'plastic wheel 30': ['nirob', '30', ['syrian', 'campbell', 'winter-white', 'roborovski', 'chinese'], []],
    'plastic wheel 21': ['nirob', '21', ['campbell', 'winter-white', 'roborovski'], []],
    'home 100 x 50': ['uthan', undefined, [...SPECIES_IDS], []],
    'home 120 x 60': ['dalan', undefined, [...SPECIES_IDS], []],
    'wire home': ['jali', undefined, [], ['syrian', 'chinese']],
    'hospital tank': ['kutir', undefined, [], []],
    'house with 7 cm doors': ['panch-kamra', '7', [...SPECIES_IDS], []],
    'house with 5 cm doors': ['panch-kamra', '5', ['campbell', 'winter-white', 'roborovski', 'chinese'], []],
    coconut: ['narkel', undefined, ['campbell', 'winter-white', 'roborovski', 'chinese'], []],
    'grass nest': ['ghasher-basa', undefined, ['campbell', 'winter-white', 'roborovski', 'chinese'], ['syrian']],
    'card tubes': ['nol', undefined, [...SPECIES_IDS], []],
    'food for Syrians': ['boro-bhoj', undefined, ['syrian'], []],
    'food for dwarfs': ['chhoto-bhoj', undefined, ['campbell', 'winter-white', 'roborovski', 'chinese'], ['syrian']],
    aspen: ['kuchi', undefined, [], [...SPECIES_IDS]],
    playpen: ['bera', undefined, ['syrian', 'campbell', 'winter-white', 'chinese'], ['roborovski']],
  }
  it.each(Object.entries(table))('%s', (_, [slug, option, right, careful]) => {
    for (const id of SPECIES_IDS) expect(level(slug, id, option), id).toBe(right.includes(id) ? 'right' : careful.includes(id) ? 'careful' : 'wrong')
  })
  it('gives every product a sentence for every species', () => {
    for (const product of products)
      for (const species of speciesList) {
        const fit = fitFor(product, versionOf(product), species)
        expect(fit.text, product.slug).toMatch(/\.$/)
        expect(fit.short.length).toBeGreaterThan(3)
      }
  })
  it('names the size she needs', () => {
    expect(fitOf(bySlug('chakka-20')!, versionOf(bySlug('chakka-20')!), 'syrian')?.text).toContain('Too small for a Syrian: she needs at least 30 cm')
  })
  it('shows a product with somebody who may have it as long as nobody is chosen', () => {
    const guest = (slug: string, option?: string) => guestFor(bySlug(slug)!, versionOf(bySlug(slug)!, option)).id
    expect(guest('chakka-30')).toBe('syrian')
    expect(guest('chakka-20')).toBe('campbell')
    expect(guest('nirob', '21')).toBe('campbell')
    expect(guest('chhoto-bhoj')).toBe('campbell')
    // Nobody lives in the hospital tank. There it is only about the scale.
    expect(guest('kutir')).toBe('syrian')
  })
  it('says nothing before somebody has chosen, or when nobody lives there', () => {
    expect(fitOf(bySlug('chakka-20')!, { wheel: 20, door: undefined }, null)).toBeUndefined()
    expect(fitOf(bySlug('chakka-20')!, { wheel: 20, door: undefined }, 'nobody')).toBeUndefined()
  })
})

describe('the hamster follows the clock', () => {
  it('runs at night and sleeps by day', () => {
    for (const hour of [19, 20, 23, 0, 3, 5]) expect(isAwake(hour), String(hour)).toBe(true)
    for (const hour of [6, 7, 10, 12, 15, 18]) expect(isAwake(hour), String(hour)).toBe(false)
  })
})

describe('bag and cheeks', () => {
  it('fills the cheeks in five steps', () => {
    expect([0, 1, 2, 3, 4, 6, 7, 10, 11, 40].map(cheekStep)).toEqual([0, 1, 2, 2, 3, 3, 4, 4, 5, 5])
  })
  it('never holds more than there is, and nothing that is sold out', () => {
    expect(addToBag([], { slug: 'dalan' }, 5)).toEqual([{ slug: 'dalan', quantity: 2 }])
    expect(addToBag([], { slug: 'gola' })).toEqual([])
    expect(addToBag([], { slug: 'unknown' })).toEqual([])
  })
  it('keeps versions apart and takes a line out at zero', () => {
    let lines: Line[] = addToBag(addToBag([], { slug: 'nirob', option: '21' }), { slug: 'nirob', option: '30' })
    expect(lines).toHaveLength(2)
    lines = setQuantity(lines, { slug: 'nirob', option: '21' }, 0)
    expect(lines).toEqual([{ slug: 'nirob', option: '30', quantity: 1 }])
    expect(pieces(lines)).toBe(1)
  })
  it('repairs what was saved', () => {
    expect(parseBag('nonsense')).toEqual([])
    expect(parseBag([{ slug: 'uthan', quantity: 99 }, { slug: 'gone', quantity: 1 }, null, { slug: 'bati', option: 'gold', quantity: 2 }, { slug: 'poka', quantity: Number.NaN }])).toEqual([
      { slug: 'uthan', quantity: 6 },
      { slug: 'bati', option: 'yellow', quantity: 2 },
    ])
  })
  it('adds up, with a van for homes and free delivery for the rest', () => {
    expect(totals([])).toMatchObject({ subtotal: 0, delivery: 0, total: 0 })
    expect(totals([{ slug: 'bati', option: 'pink', quantity: 2 }])).toMatchObject({ subtotal: 480, delivery: 80, total: 560, untilFree: 4520 })
    expect(totals([{ slug: 'chakka-30', quantity: 2 }])).toMatchObject({ subtotal: 5200, delivery: 0 })
    expect(totals([{ slug: 'uthan', quantity: 1 }], 'outside')).toMatchObject({ subtotal: 8900, delivery: 1500, untilFree: 0 })
  })
})

describe('search and filters', () => {
  it('finds things by name, by Bangla name and by what people call them', () => {
    expect(search(products, 'cage').map((p) => p.slug)).toEqual(['uthan', 'dalan', 'jali', 'kutir'])
    expect(search(products, 'wheels 21').map((p) => p.slug)).toEqual(['nirob'])
    expect(search(products, 'বাটি').map((p) => p.slug)).toEqual(['bati'])
    expect(search(products, 'zebra')).toEqual([])
  })
  it('leaves out what is wrong for her only when asked', () => {
    const wheels = { ...NO_FILTERS, room: 'run' as const }
    expect(find(wheels, 'syrian').map((p) => p.slug)).toContain('chakka-20')
    expect(find({ ...wheels, fits: true }, 'syrian').map((p) => p.slug)).toEqual(['chakka-30', 'nirob', 'piri'])
    expect(find({ ...wheels, fits: true }, null)).toHaveLength(5)
  })
  it('sorts by price and survives the address bar', () => {
    const prices = find({ ...NO_FILTERS, sort: 'low' }, null).map((p) => p.price)
    expect(prices[0]).toBe(120)
    const filters = { q: 'clay', room: 'eat' as const, fits: true, stock: true, sort: 'high' as const }
    expect(readFilters(writeFilters(filters))).toEqual(filters)
    expect(readFilters(new URLSearchParams('room=cellar&sort=random'))).toEqual(NO_FILTERS)
  })
})

describe('food', () => {
  it('counts the days in a bag', () => {
    expect(daysFor(1000, SPECIES.syrian)).toEqual([100, 100])
    expect(daysText(daysFor(1000, SPECIES.syrian))).toBe('100 days')
    expect(daysText(daysFor(1000, SPECIES.roborovski))).toBe('125 to 200 days')
    expect(daysFor(0, SPECIES.chinese)).toEqual([0, 0])
  })
  it('knows what a month costs', () => {
    expect(monthlyPrice(560, 1000, SPECIES.syrian)).toBe(168)
    expect(monthlyPrice(590, 1000, SPECIES.campbell)).toBe(142)
  })
})

describe('home builder', () => {
  const plan = (change: Partial<Plan> = {}): Plan => ({ ...START, ...change })

  it('keeps the bedding on the side of the wheel so low that the wheel turns', () => {
    // 50 cm high, 33 cm of wheel, 1 cm of air: 16 cm are left.
    const m = measure(plan({ wheel: 'chakka-30', depth: 28 }))
    expect(m).toMatchObject({ limit: 16, low: 16, deep: 28, turns: true, air: 1 })
    expect(check(plan({ wheel: 'chakka-30', depth: 28 })).find((c) => c.id === 'lid')).toMatchObject({ state: 'good' })
    expect(measure(plan({ wheel: 'chakka-30', depth: 10 }))).toMatchObject({ low: 10, air: 7 })
  })
  it('notices a wheel that hits the lid', () => {
    const low = plan({ home: 'kutir', wheel: 'chakka-30', stand: true })
    expect(measure(low).turns).toBe(false)
    expect(check(low).find((c) => c.id === 'lid')).toMatchObject({ state: 'bad', text: 'The wheel hits the lid. It is 11 cm too high.' })
    expect(measure(plan({ wheel: 'chakka-30', stand: true, depth: 28 }))).toMatchObject({ foot: 15, low: 15, air: 2, turns: true })
  })
  it('counts litres and sacks', () => {
    // 100 x 50 cm: 55% at 28 cm and 45% at 16 cm.
    const m = measure(plan({ wheel: 'chakka-30', depth: 28 }))
    expect(m.litres).toBe(113)
    expect(m.litresLater).toBe(38)
    expect(sacksFor('kagoj-60', 113)).toEqual([{ slug: 'kagoj-60', quantity: 2 }])
    expect(sacksFor('kagoj-60', 80)).toEqual([{ slug: 'kagoj-60', quantity: 1 }, { slug: 'kagoj-30', quantity: 1 }])
    expect(sacksFor('kagoj-60', 120)).toEqual([{ slug: 'kagoj-60', quantity: 2 }])
    expect(sacksFor('shon', 113)).toEqual([{ slug: 'shon', quantity: 4 }])
  })
  it('lists what is missing on the first day', () => {
    expect(missing(plan()).map((c) => c.id)).toEqual(['depth', 'wheel', 'hide', 'sand'])
    expect(missing(plan({ hamster: 'roborovski' })).map((c) => c.id)).toEqual(['depth', 'hide', 'sand'])
    expect(missing(plan({ home: 'jali', hamster: 'campbell' })).map((c) => c.id)).toContain('bars')
    expect(missing(plan({ home: 'kutir' })).map((c) => c.id)).toContain('floor')
  })
  it('can put every home right for every species', () => {
    for (const hamster of SPECIES_IDS)
      for (const home of HOMES)
        for (const wheel of ['', ...WHEELS]) {
          const done = putRight(plan({ hamster, home, wheel, stand: true }))
          expect(missing(done), `${hamster} ${home} ${wheel}`).toEqual([])
          expect(isRight(done)).toBe(true)
        }
  })
  it('never needs more than the shop has', () => {
    for (const home of HOMES)
      for (const bedding of ['kagoj-60', 'mishal', 'shon', 'kuchi']) {
        const full = plan({ home, bedding, wheel: 'chakka-20', hide: 'panch-kamra:7', sand: true, tunnel: 'nol', depth: homeOf(plan({ home })).home.bedding })
        const list = shoppingList(full)
        expect(list.reduce<Line[]>((lines, line) => addToBag(lines, line, line.quantity), [])).toEqual(list)
      }
  })
  it('makes a list for the bag', () => {
    const list = shoppingList(putRight(plan()))
    expect(list.map((l) => l.slug)).toEqual(['uthan', 'kagoj-60', 'chakka-30', 'panch-kamra', 'bali-snan', 'bali', 'fota', 'nol'])
    expect(totals(list).subtotal).toBe(8900 + 2 * 1450 + 2600 + 1650 + 650 + 420 + 380 + 190)
  })
  it('fits into a link and comes back unchanged', () => {
    const done = putRight(plan({ hamster: 'chinese', bedding: 'mishal', home: 'dalan', stand: true }))
    expect(readPlan(writePlan(done))).toEqual(done)
    expect(readPlan(writePlan(START))).toEqual(START)
  })
  it('opens damaged links', () => {
    expect(readPlan(new URLSearchParams('home=castle&cm=900&wheel=square&for=dog'))).toMatchObject({ home: 'uthan', depth: 30, wheel: '', hamster: 'syrian' })
    expect(readPlan(new URLSearchParams(), 'chinese')).toEqual({ ...START, hamster: 'chinese' })
  })
})

describe('true scale', () => {
  it('draws a product and a hamster with the same number of units for a centimetre', () => {
    for (const product of products) {
      const { art } = versionOf(product)
      for (const id of SPECIES_IDS) {
        const at = pair(art, id)
        expect(at.scale, `${art} ${id}`).toBeGreaterThan(0)
        // both stay inside the hollow
        expect(at.product, `${art} ${id}`).toBeGreaterThanOrEqual(-8.21)
        expect(at.product + widthOf(boxOf(art)) * at.scale, `${art} ${id}`).toBeLessThanOrEqual(8.21)
        expect(at.hamster + lengthOf(id) * at.scale, `${art} ${id}`).toBeLessThanOrEqual(8.21)
      }
    }
  })
  it('has a ruler that is long enough and has round numbers', () => {
    const one = stage('uthan', 'syrian', { width: 32, height: 21 })
    expect(one.ruler % one.step).toBe(0)
    expect(one.ruler).toBeGreaterThanOrEqual(widthOf(boxOf('uthan')) + lengthOf('syrian'))
    expect(one.ruler * one.scale).toBeLessThanOrEqual(32.001)
    expect(stage('bati', undefined, { width: 32, height: 21 }).step).toBe(2)
  })
  it('puts all five on one shelf without touching each other or the ends', () => {
    for (const [width, scale] of [[34.2, 0.6], [101, 1.6]] as const) {
      const starts = lineUp(SPECIES_IDS, width, scale)
      const ends = starts.map((x, i) => x + lengthOf(SPECIES_IDS[i]!) * scale)
      expect(starts[0]).toBeGreaterThan(0)
      expect(ends.at(-1)).toBeLessThan(width)
      for (let i = 1; i < starts.length; i++) expect(starts[i]).toBeGreaterThan(ends[i - 1]!)
    }
  })
  it('makes the hamsters as long as the facts say', () => {
    expect(lengthOf('syrian')).toBeGreaterThan(13)
    expect(lengthOf('roborovski')).toBeGreaterThanOrEqual(4)
    expect(lengthOf('roborovski')).toBeLessThanOrEqual(5)
    expect(lengthOf('campbell')).toBeLessThanOrEqual(10)
  })
  it('knows the size of every drawing', () => {
    for (const product of products) for (const value of product.options?.values ?? [undefined]) expect(pictures, product.slug).toHaveProperty(versionOf(product, value?.id).art)
  })
})

describe('what it costs', () => {
  it('adds up real products for the first month, in a home where everything is right', () => {
    for (const id of SPECIES_IDS) {
      const { plan, lines, total } = firstMonth(id)
      expect(isRight(plan), id).toBe(true)
      expect(total).toBe(lines.reduce((sum, line) => sum + versionOf(line.product, line.option).price * line.quantity, 0))
      expect(lines.map((line) => line.slug)).toContain(SPECIES[id].mix)
      expect(lines.map((line) => line.slug)).toContain('palki')
    }
  })
  it('counts food, bedding, sand and twigs for every other month', () => {
    const { parts, total } = everyMonth('syrian')
    expect(parts.length).toBe(4)
    expect(total).toBe(parts.reduce((sum, part) => sum + part.price, 0))
    expect(total).toBeLessThan(firstMonth('syrian').total / 4)
  })
})

describe('text', () => {
  it('keeps a number with its unit, and "a" with its word', () => {
    expect(keep('Pine and glass home, 100 x 50 cm')).toBe('Pine and glass home, 100\u00a0x\u00a050\u00a0cm')
    expect(keep('The door is 5.5 cm wide, 3 kg of sand in it')).toBe('The door is 5.5\u00a0cm wide, 3\u00a0kg of sand in it')
    expect(keep('Seeds in 3 colours, 2 x a day')).toBe('Seeds in 3 colours, 2 x a\u00a0day')
    expect(keep('A house or a nest')).toBe('A\u00a0house or a\u00a0nest')
  })
  it('says what 7 cm are when the word Doors is not next to it', () => {
    const nameIn = (slug: string, option: string) => nameOf(versionOf(bySlug(slug)!, option).option!)
    expect(nameIn('panch-kamra', '7')).toBe('7\u00a0cm doors')
    expect(nameIn('nirob', '30')).toBe('30\u00a0cm')
    expect(nameIn('bati', 'yellow')).toBe('Sunflower')
  })
})

describe('the drawings', () => {
  const missingOf = (paths: string[]) => paths.filter((path) => !existsSync(`public/art/${path}.avif`))
  const versions = products.flatMap((p) => (p.options?.values ?? [undefined]).map((v) => versionOf(p, v?.id)))

  it('exist for every version of every product, and in layers for every wheel', () => {
    expect(missingOf(versions.flatMap((v) => GOODS_WIDTHS.map((width) => `goods/${v.art}-${width}`)))).toEqual([])
    expect(missingOf(versions.filter((v) => v.wheel).flatMap((v) => ['back', 'marks', 'front'].map((layer) => `builder/${v.art}-${layer}`)))).toEqual([])
  })
  it('exist for every home and bedding in the builder', () => {
    expect(missingOf(HOMES.flatMap((home) => ['back-1', 'back-2', 'front-1', 'front-2'].map((layer) => `builder/${home}-${layer}`)))).toEqual([])
    expect(missingOf(BEDDINGS.flatMap((bed) => ['plain', 'dug'].map((layer) => `builder/${bed.split('-')[0]}-${layer}`)))).toEqual([])
  })
  it('exist for all five hamsters in every pose', () => {
    const poses = ['sit-0', 'sit-1', 'sit-2', 'sleep'].flatMap((pose) => [`${pose}-520`, `${pose}-840`]).concat('side-300', 'side-900', 'run', 'blink', 'cheeks', 'peek-0', 'peek-1', 'peek-2', 'peek-3', 'peek-4', 'peek-5')
    expect(missingOf(SPECIES_IDS.flatMap((id) => poses.map((pose) => `hamsters/${id}-${pose}`)))).toEqual([])
  })
})
