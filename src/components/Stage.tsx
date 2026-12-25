import type { CSSProperties } from 'react'
import { Link } from 'react-router'
import type { Product, Version } from '../data/products'
import { inRoom } from '../data/products'
import { ROOMS } from '../data/rooms'
import type { Species } from '../data/species'
import { boxOf, heightOf, sideBox, sideSet, vw, widthOf } from '../lib/art'
import { isAwake, useNow } from '../lib/clock'
import { guestFor } from '../lib/fit'
import { marginOf, stage } from '../lib/scale'
import { Goods } from './Goods'
import { RoomArt } from './RoomArt'
import { Ruler } from './Ruler'
import { Runner } from './Runner'

/** The free space in the painted room, in its own units: on a phone and on a laptop. */
const SPACE = { p: { width: 32.5, height: 21.5 }, w: { width: 55, height: 31 } }
const round = (n: number) => Math.round(n * 1000) / 1000

interface Props {
  product: Product
  version: Version
  species: Species | undefined
  /** true: next to the hamster. false: the product alone, larger. */
  together: boolean
  /** She may use it: then she runs in the wheel. */
  right: boolean
}

/** A product at its real size next to your hamster, with a ruler in front of both. */
export function Stage({ product, version, species, together, right }: Props) {
  const now = useNow()
  const her = species ?? guestFor(product, version)
  // At night she runs in the wheel, by day she stands next to it. The finished page does not know the hour, so it holds both scenes, and CSS shows one.
  const wheel = together && version.wheel !== undefined && right
  const scenes = !wheel ? [false] : now ? [isAwake(now.getHours())] : [true, false]
  return (
    <div className="stage">
      <RoomArt name="stage" first wideFrom={900} sizes="(min-width: 900px) 56vw, (min-width: 700px) 52vw, 100vw" />
      <p className="sign">
        <Link to={`/shop?room=${product.room}`}>
          <b>{ROOMS[product.room].name}</b> <span>See all {inRoom(product.room).length}</span>
        </Link>
      </p>
      {scenes.map((runs) => <Scene key={runs ? 'runs' : 'stands'} product={product} version={version} her={her} together={together} runs={runs} />)}
    </div>
  )
}

function Scene({ product, version, her, together, runs }: { product: Product; version: Version; her: Species; together: boolean; runs: boolean }) {
  const box = boxOf(version.art)
  const side = sideBox(her.id)
  const beside = together && !runs
  const phone = stage(version.art, beside ? her.id : undefined, SPACE.p)
  const wide = stage(version.art, beside ? her.id : undefined, SPACE.w)
  const vars: Record<string, string | number> = {}
  for (const [letter, at] of Object.entries({ p: phone, w: wide })) {
    vars[`--${letter}-cm`] = round(at.scale)
    vars[`--${letter}-at`] = round(at.product)
    vars[`--${letter}-her`] = round(at.hamster)
  }
  const { ruler, step } = phone
  Object.assign(vars, { '--ruler': ruler, '--w': widthOf(box), '--h': heightOf(box), '--low': box[1], '--her-w': round(widthOf(side)), '--her-h': round(heightOf(side)), '--her-low': round(side[1]), '--margin': round(marginOf(her.id)) })

  // The room is 39 units wide on a phone and 67 on a laptop, see .stage in shop.css.
  const sizes = `(min-width: 900px) ${vw(widthOf(box) * wide.scale, 67, 54)}, (min-width: 700px) ${vw(widthOf(box) * phone.scale, 39, 52)}, ${vw(widthOf(box) * phone.scale, 39)}`
  // The scene of a wheel that CSS hides must not load its pictures.
  const eager = version.wheel === undefined
  return (
    <div className={runs ? 'stage__set stage__set--runs' : 'stage__set'} data-hers={her.id} style={vars as CSSProperties}>
      {runs ? (
        <Runner wheel={version.art} species={her.id} always label={`${product.name} with a ${her.name} hamster running in it`} />
      ) : (
        <Goods art={version.art} alt={`${product.name}, ${product.what}`} sizes={sizes} className="stage__thing" eager={eager} />
      )}
      {beside && (
        <img data-her={her.id} className="stage__her" {...sideSet(her.id)} sizes="(min-width: 700px) 26vw, 45vw" alt={`${her.name} hamster at the same scale`} loading={eager ? 'eager' : 'lazy'} />
      )}
      <Ruler length={ruler} step={step} />
    </div>
  )
}
