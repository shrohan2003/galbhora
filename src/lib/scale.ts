import { SPECIES, type SpeciesId } from '../data/species'
import { boxOf, heightOf, sideBox, widthOf } from './art'

/** Where the tail ends and the nose begins in the side drawings, in drawn units. They all look to the right. */
const BODY: Record<SpeciesId, [tail: number, nose: number]> = { syrian: [-0.1, 13.7], campbell: [0.9, 13.5], 'winter-white': [0.9, 13.7], roborovski: [1.8, 13.7], chinese: [-3.3, 14] }

/** Her length from tail to nose in cm, as she stands. */
export const lengthOf = (species: SpeciesId) => (BODY[species][1] - BODY[species][0]) * SPECIES[species].unit
/** The empty strip on the left of her picture, in cm. */
export const marginOf = (species: SpeciesId) => BODY[species][0] * SPECIES[species].unit - sideBox(species)[0]

/**
 * A product and her shadow in one small picture, both at the same scale. Results are in units of the picture, x from its middle.
 * With room enough she stands on the left and looks at the thing. Otherwise she stands behind it and looks out on the right.
 */
export function pair(art: string, species: SpeciesId, room = { width: 16.4, height: 11.4 }) {
  const box = boxOf(art)
  const her = lengthOf(species)
  const scale = Math.min((room.width * 0.8) / widthOf(box), room.height / heightOf(box), (room.width * 0.88) / her)
  const product = widthOf(box) * scale
  const hamster = her * scale
  const both = product + hamster + 0.3
  const beside = both <= room.width
  const end = Math.min(both, room.width) / 2
  return { scale, product: beside ? end - product : -end, hamster: beside ? -end : end - hamster, beside }
}

/**
 * Several hamsters next to each other on a shelf, with the same gap everywhere.
 * Gives the left end of each body in units, from the left end of the shelf. scale is units for one cm.
 */
export function lineUp(species: readonly SpeciesId[], width: number, scale: number) {
  const bodies = species.reduce((sum, id) => sum + lengthOf(id) * scale, 0)
  const gap = (width - bodies) / (species.length + 1)
  let x = 0
  return species.map((id) => {
    x += gap
    const left = x
    x += lengthOf(id) * scale
    return left
  })
}

/** Space between her nose and the product on the large picture, in cm. */
const GAP = 1.5

/** The large picture on a product page: she, the product, and a ruler below both. In units, from the left end of the ruler. */
export function stage(art: string, species: SpeciesId | undefined, room: { width: number; height: number }) {
  const box = boxOf(art)
  const her = species ? lengthOf(species) + GAP : 0
  const total = her + widthOf(box)
  /** A number is written every so many cm. */
  const step = [1, 2, 5, 10, 20, 50].find((s) => total / s <= 9) ?? 50
  const ruler = Math.ceil(total / step) * step
  const scale = Math.min(room.width / ruler, room.height / heightOf(box))
  const start = (ruler - total) / 2
  return { scale, hamster: start * scale, product: (start + her) * scale, ruler, step }
}
