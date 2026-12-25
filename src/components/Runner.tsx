import type { CSSProperties } from 'react'
import type { SpeciesId } from '../data/species'
import { SPECIES } from '../data/species'
import { asset } from '../lib/asset'
import { boxOf, heightOf, widthOf } from '../lib/art'
import { Goods } from './Goods'

interface Props {
  wheel: string
  species: SpeciesId
  /** Runs whatever the clock says. */
  always?: boolean
  /** The wheel stands still and nobody is in it. */
  empty?: boolean
  /** What the picture shows. Leave it out when the name stands next to it. */
  label?: string
}

/**
 * A wheel with somebody in it. Three layers: the back, the marks that turn, the rim in front of her feet.
 * By day the wheel stands still and empty (html[data-awake='no'], see burrow.css).
 */
export function Runner({ wheel, species, always, empty, label }: Props) {
  const box = boxOf(`wheel-${wheel}`)
  const run = boxOf('run')
  const { unit } = SPECIES[species]
  const w = widthOf(box)
  const h = heightOf(box)
  const layer = (name: string) => asset(`/art/builder/${wheel}-${name}.avif`)
  const r = w / 2.2
  // All in percent of the wheel, so it can be any size.
  const vars = {
    '--ratio': `${w} / ${h}`,
    '--run-w': `${((widthOf(run) * unit) / w) * 100}%`,
    '--run-r': `${widthOf(run)} / ${heightOf(run)}`,
    '--run': `url(${asset(`/art/hamsters/${species}-run.avif`)})`,
    // the middle of the disc and the lowest point of the track, see wheel() in art/goods.py
    '--axis': `${((box[3] - 2.6 - 1.062 * r) / h) * 100}%`,
    '--track': `${((2.8 + 0.055 * r - box[1]) / h) * 100}%`,
  } as CSSProperties
  return (
    <span className={`runner thing__pic ${always ? 'runner--always' : ''} ${empty ? 'runner--empty' : ''}`} style={vars} role={label && 'img'} aria-label={label}>
      <Goods art={wheel} sizes="(min-width: 1240px) 13vw, 46vw" className="runner__still" />
      <img className="runner__back" src={layer('back')} width={480} height={Math.round((480 * h) / w)} alt="" loading="lazy" />
      <img className="runner__marks" src={layer('marks')} width={480} height={Math.round((480 * h) / w)} alt="" loading="lazy" />
      {!empty && <i className="runner__her" data-hers={species}><i /></i>}
      <img className="runner__front" src={layer('front')} width={480} height={Math.round((480 * h) / w)} alt="" loading="lazy" />
    </span>
  )
}
