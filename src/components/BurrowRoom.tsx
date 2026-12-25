import type { CSSProperties } from 'react'
import { Link } from 'react-router'
import { bySlug, inRoom, versionOf } from '../data/products'
import { ROOMS, type RoomId } from '../data/rooms'
import { boxOf, heightOf, PHONE, vw, WIDE, widthOf, type RoomArt as Laid } from '../lib/art'
import { bestVersion } from '../lib/filters'
import { fitOf } from '../lib/fit'
import { hamster, useSpecies } from '../lib/hamster'
import { taka } from '../lib/money'
import { FitMark } from './FitMark'
import { Goods } from './Goods'
import { RoomArt } from './RoomArt'
import { Runner } from './Runner'

const round = (n: number) => Math.round(n * 100) / 100

/** Where a thing stands in one of the two layouts, in units of the scene. */
function place(room: Laid | undefined, slug: string, letter: 'p' | 'w'): Record<string, number> {
  const item = room?.items.find(([name]) => name.startsWith(slug))
  if (!room || !item) return {}
  const [name, x] = item
  const box = boxOf(name)
  const scale = room.scale ?? 1
  return {
    [`--${letter}x`]: x,
    [`--${letter}l`]: round(box[0] * scale),
    [`--${letter}w`]: round(widthOf(box) * scale),
    [`--${letter}h`]: round(heightOf(box) * scale),
    [`--${letter}b`]: round(room.floor * 0.5 + box[1] * scale),
  }
}

/** A phone shows 39 units of the scene, a tablet two or three rooms side by side, a laptop the whole burrow of 144. */
const sizesOf = (phone = 0, wide = 0) => `(min-width: 1240px) ${vw(wide, 144)}, (min-width: 980px) ${vw(phone, 39 * 3)}, (min-width: 700px) ${vw(phone, 39 * 2)}, ${vw(phone, 39)}`

/** One part of the shop: a painted room, a few things in it at their true size, and a sign that leads to the rest. */
export function BurrowRoom({ id }: { id: RoomId }) {
  const phone = PHONE[id]!
  const wide = WIDE[id]!
  const choice = hamster.use()
  const species = useSpecies()
  const room = ROOMS[id]
  const slugOf = (name: string) => (bySlug(name) ? name : name.replace(/-\d+$/, ''))
  const onPhone = phone.items.map(([name]) => slugOf(name))
  const onWide = wide.items.map(([name]) => slugOf(name))
  const [atX = 0, atY = 0] = wide.at ?? []
  const count = inRoom(id).length
  // At night she runs in the wheel that is right for her.
  const runsIn = species && species.wheel <= 20 ? 'chakka-20' : 'chakka-30'

  const style = { '--h': phone.h, '--f': phone.floor, '--n': onPhone.length, '--N': onWide.length, '--W': wide.w, '--H': wide.h, '--X': atX, '--Y': atY } as CSSProperties
  return (
    <section className={`room room--${id} room--${phone.title}`} aria-labelledby={`room-${id}`} style={style}>
      <div className="room__scene">
        <RoomArt name={id} />
        <i className="room__way" />
        <h2 id={`room-${id}`} className="sign">
          <Link to={`/shop?room=${id}`}>
            <b>{room.name}</b> <span>See all {count}</span>
          </Link>
        </h2>
        <ul>
          {[...new Set([...onWide, ...onPhone])].map((slug) => {
            const product = bySlug(slug)!
            const version = versionOf(product, bestVersion(product, choice))
            const fit = fitOf(product, version, choice)
            const spot = { ...place(phone, slug, 'p'), ...place(wide, slug, 'w') }
            const only = !onPhone.includes(slug) ? 'thing--wide' : !onWide.includes(slug) ? 'thing--phone' : ''
            return (
              <li key={slug} className={`thing ${only}`} style={spot as CSSProperties}>
                <Link to={`/products/${slug}`}>
                  {slug === runsIn ? <Runner wheel={slug} species={species?.id ?? 'syrian'} /> : <Goods art={version.art} sizes={sizesOf(spot['--pw'], spot['--ww'])} className="thing__pic" />}
                  <span className="thing__words">
                    <b>{product.name}</b>
                    <span className="num">{taka(version.price)}</span>
                    {fit && <FitMark fit={fit} quiet />}
                  </span>
                </Link>
              </li>
            )
          })}
        </ul>
      </div>
    </section>
  )
}
