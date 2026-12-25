import type { Product, Version } from '../data/products'
import { FLOOR, SPECIES, speciesList, type Choice, type Species } from '../data/species'

/** right: good for her. careful: works, with a condition. wrong: do not buy it for her. */
export type Level = 'right' | 'careful' | 'wrong'
export interface Fit {
  level: Level
  /** Two or three words for small places. */
  short: string
  text: string
}

const right = (s: Species, more = ''): Fit => ({ level: 'right', short: 'Right for her', text: `Right for ${s.one}.${more && ` ${more}`}` })
const careful = (short: string, text: string): Fit => ({ level: 'careful', short, text })
const wrong = (short: string, text: string): Fit => ({ level: 'wrong', short, text })

/** Checks one version of a product for one species. The numbers come from data/species.ts. */
export function fitFor(product: Product, version: Pick<Version, 'wheel' | 'door'>, s: Species): Fit {
  if (version.wheel !== undefined) {
    if (version.wheel < s.wheel) return wrong('Too small', `Too small for ${s.one}: she needs at least ${s.wheel} cm, or her back bends when she runs.`)
    return right(s, version.wheel - s.wheel >= 8 ? 'Larger than she needs, which is fine.' : `She needs ${s.wheel} cm or more.`)
  }

  if (product.home) {
    const { floor, height, bars, bedding } = product.home
    if (floor[0] < FLOOR.w || floor[1] < FLOOR.d) return wrong('Hospital only', `Too small to live in. Every hamster needs a floor of ${FLOOR.w} x ${FLOOR.d} cm or more. For a few days after an operation it is right.`)
    if (height < s.height) return wrong('Too low', `Too low for ${s.one}: she needs ${s.height} cm of height.`)
    if (bars !== undefined && bars > s.bars) return wrong('Gaps too wide', `Not for ${s.one}: the gaps are ${bars * 10} mm wide, and she squeezes through anything over ${s.bars * 10} mm.`)
    if (bedding < 25) return careful('Too shallow to dig', `Large enough for ${s.one}, but only ${bedding} cm deep. She also needs a place to dig.`)
    return right(s, `Deep enough to dig: ${bedding} cm.`)
  }

  if (version.door !== undefined && version.door < s.door) {
    if (product.slug === 'ghasher-basa') return careful('She widens it', `The door is ${version.door} cm wide and ${s.one} needs ${s.door} cm. It is hay, so she makes it wider in one night.`)
    return wrong('Door too narrow', `The door is too narrow for ${s.one}: ${version.door} cm. With full cheeks she needs ${s.door} cm.`)
  }

  if (product.food === 'syrian' && s.mix !== product.slug) return wrong('Too rich', `Not for ${s.one}: too much maize and sunflower. Small hamsters get diabetes easily. Take Chhoto Bhoj.`)
  if (product.food === 'dwarf' && s.mix !== product.slug) return careful('Seeds are small', 'She can eat it, but Boro Bhoj is made for her size and has more protein from larger seeds.')
  if (product.slug === 'kuchi') return careful('Second choice', `Safe for ${s.one} in one corner of the home. For the rest take paper.`)
  if (product.slug === 'bera' && s.id === 'roborovski') return careful('She is too quick', 'Think twice: a Roborovski is hard to catch again. A larger sand bath gives her more.')
  if (product.slug === 'bali-snan' && s.id === 'roborovski') return right(s, 'She comes from the desert and needs it more than the others.')
  return right(s)
}

/** What a visitor sees. Without a species there is nothing to check. */
export const fitOf = (product: Product, version: Pick<Version, 'wheel' | 'door'>, choice: Choice | null): Fit | undefined =>
  choice && choice !== 'nobody' ? fitFor(product, version, SPECIES[choice]) : undefined

/** Who is drawn next to a product as long as the visitor has chosen nobody: the first of the five who may have it. */
export const guestFor = (product: Product, version: Pick<Version, 'wheel' | 'door'>): Species =>
  speciesList.find((species) => fitFor(product, version, species).level === 'right') ?? SPECIES.syrian

/** All five at once, for the product page. */
export const whoFits = (product: Product, version: Pick<Version, 'wheel' | 'door'>) => speciesList.map((species) => ({ species, fit: fitFor(product, version, species) }))
