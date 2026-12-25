import burrow from '../data/burrow.json'
import pictures from '../data/pictures.json'
import { SPECIES, type SpeciesId } from '../data/species'
import { asset } from './asset'

export type Box = readonly [left: number, bottom: number, right: number, top: number]

const boxes = pictures as unknown as Record<string, Box | undefined>
/** The space a drawing takes, in centimetres. (0, 0) is where the thing stands. */
export const boxOf = (name: string): Box => boxes[name] ?? [-10, -1, 10, 20]
export const widthOf = ([left, , right]: Box) => right - left
export const heightOf = ([, bottom, , top]: Box) => top - bottom

export interface RoomArt {
  w: number
  h: number
  floor: number
  title?: string
  scale?: number
  at?: number[]
  items: [slug: string, x: number][]
}
export const PHONE = burrow.phone as unknown as Record<string, RoomArt | undefined>
export const WIDE = burrow.wide as unknown as Record<string, RoomArt | undefined>

/** Every product drawing is there in five widths. The browser takes the one that fits, if `sizes` is right. */
export const GOODS_WIDTHS = [160, 280, 420, 640, 960]
export const goodsSet = (art: string) => ({
  src: asset(`/art/goods/${art}-420.avif`),
  srcSet: GOODS_WIDTHS.map((width) => `${asset(`/art/goods/${art}-${width}.avif`)} ${width}w`).join(', '),
})
/** For `sizes`: something that takes `units` of a scene that is `across` units wide and fills `share` percent of the window. */
export const vw = (units: number, across: number, share = 100) => `${Math.ceil((units / across) * share * 10) / 10}vw`
export const hamsterSet = (species: SpeciesId, pose: 'sit-0' | 'sit-1' | 'sit-2' | 'sleep') => ({
  src: asset(`/art/hamsters/${species}-${pose}-520.avif`),
  srcSet: `${asset(`/art/hamsters/${species}-${pose}-520.avif`)} 520w, ${asset(`/art/hamsters/${species}-${pose}-840.avif`)} 840w`,
})

/** The side view. Her shadow uses the same file as a mask, and browsers load masks the crossorigin way, so the picture does too. */
export const sideSet = (species: SpeciesId) => ({
  src: asset(`/art/hamsters/${species}-side-300.avif`),
  srcSet: `${asset(`/art/hamsters/${species}-side-300.avif`)} 300w, ${asset(`/art/hamsters/${species}-side-900.avif`)} 900w`,
  crossOrigin: 'anonymous' as const,
  width: 300,
  height: 141,
})

/** The side view of one kind, in real centimetres. */
export function sideBox(species: SpeciesId): Box {
  const { unit } = SPECIES[species]
  return boxOf('side').map((v) => v * unit) as unknown as Box
}
