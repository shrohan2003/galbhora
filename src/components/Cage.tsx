import type { CSSProperties, ReactNode } from 'react'
import { SPECIES } from '../data/species'
import { boxOf, heightOf, sideBox, sideSet, widthOf, type Box } from '../lib/art'
import { asset } from '../lib/asset'
import { DIG_SHARE, homeOf, measure, pick, type Plan } from '../lib/plan'
import { marginOf } from '../lib/scale'
import { Goods } from './Goods'
import { Runner } from './Runner'

/** Every home is drawn at the same scale, so a larger one really gets larger. The bench is this many cm wide. */
export const BENCH = 134
/** How high the floor of each home lies above the bench, as in art/builder.py. */
const FLOORS: Record<string, number> = { uthan: 4, dalan: 4, jali: 2, kutir: 2 }
/** From this depth on you see what she has dug. */
const DUG_FROM = 20
const ALONG = { shaft: 9, bedroom: 34.5, bedroomFloor: -21.4 }

const cm = (n: number) => `calc(var(--c) * ${Math.round(n * 100) / 100})`

/** Lifts something by so many cm. A transform, so that it glides when the bedding gets deeper. */
const lift = (y: number) => `translateY(${cm(-y)})`

/** Puts something at a place in the home. x and y are where it stands, in cm. */
const place = (box: Box, x: number, y: number): CSSProperties => ({ left: cm(x + box[0]), bottom: cm(box[1]), width: cm(widthOf(box)), transform: lift(y) })

/** A tall picture of bedding behind a window. It is moved up as far as there is bedding in the home. */
function Layer({ picture, x, y, width, depth, children, side }: { picture: string; x: number; y: number; width: number; depth: number; side: 'left' | 'right'; children?: ReactNode }) {
  const box = boxOf(picture.endsWith('dug') ? 'bed-dug' : 'bed-plain')
  return (
    <div className={`cage__bed cage__bed--${side}`} style={{ left: cm(x), bottom: cm(y), width: cm(width), height: cm(heightOf(box)) }}>
      <img src={asset(`/art/builder/${picture}.avif`)} width={760} height={Math.round((760 * heightOf(box)) / widthOf(box))} alt="" style={{ width: cm(Math.max(width, widthOf(box))), transform: lift(depth + box[1]) }} />
      {children}
    </div>
  )
}

/** The home cut open, seen from the side. Everything in it is drawn to scale and stands where the plan puts it. */
export function Cage({ plan, awake, movedIn }: { plan: Plan; awake: boolean; movedIn: boolean }) {
  const home = homeOf(plan)
  const box = boxOf(`home-${home.slug}`)
  const m = measure(plan)
  const her = SPECIES[plan.hamster]
  const wheel = pick(plan.wheel)
  const hide = pick(plan.hide)
  const tunnel = plan.tunnel === 'nol' ? 'nol-one' : plan.tunnel
  const bed = plan.bedding.split('-')[0]!

  // Zero is the left edge of the picture and the bench it stands on.
  const middle = -box[0]
  const left = middle - m.width / 2
  const floor = FLOORS[home.slug] ?? 4
  const wall = left + m.width * (1 - DIG_SHARE)
  const right = left + m.width
  const low = floor + m.low
  const deep = floor + m.deep
  const wheelAt = wheel ? left + 1 + widthOf(boxOf(`wheel-${wheel.version.art}`)) / 2 : 0
  const hideBox = hide && boxOf(hide.version.art)
  // The flat house stands over her way down. Everything smaller leaves the hole open.
  const hideAt = hideBox ? wall + (widthOf(hideBox) > 25 ? widthOf(hideBox) / 2 + 0.5 : ALONG.shaft + 6 + widthOf(hideBox) / 2) : 0
  const bath = boxOf('bali-snan')
  /** Keeps the deep side deep. */
  const board = boxOf('divider')
  const water = plan.water && boxOf(plan.water)
  const layer = (name: string) => asset(`/art/builder/${home.slug}-${name}`)
  const runs = movedIn && awake && !!wheel
  const sleeps = movedIn && !awake && m.deep >= DUG_FROM + 3
  const sleepBox = boxOf('sleep').map((v) => v * her.unit) as unknown as Box

  const picture = (name: string) => (
    <img className="cage__home" src={layer(`${name}-1.avif`)} srcSet={`${layer(`${name}-1.avif`)} 760w, ${layer(`${name}-2.avif`)} 1300w`} sizes="(min-width: 900px) 48vw, 94vw" width={760} height={Math.round((760 * heightOf(box)) / widthOf(box))} alt="" />
  )

  return (
    <div className="cage" style={{ width: cm(widthOf(box)), height: cm(heightOf(box)), marginLeft: cm((BENCH - 126) / 2) }} aria-hidden="true">
      {picture('back')}
      <div className="cage__inside" style={{ bottom: cm(-box[1]) }}>
        <Layer side="left" picture={`${bed}-plain`} x={left} y={floor} width={wall - left} depth={m.low}>
          {m.low >= 6 && <b className="num">{m.low} cm</b>}
        </Layer>
        <Layer side="right" picture={`${bed}-${m.deep >= DUG_FROM ? 'dug' : 'plain'}`} x={wall} y={floor} width={right - wall} depth={m.deep}>
          {m.deep >= 6 && <b className="num">{m.deep} cm</b>}
        </Layer>
        {m.deep > m.low + 2 && (
          <div className="cage__bed" style={{ left: cm(wall + board[0]), bottom: cm(floor), width: cm(widthOf(board)), height: cm(heightOf(board)) }}>
            <img src={asset('/art/builder/divider.avif')} width={44} height={511} alt="" style={{ width: '100%', transform: lift(m.deep + board[1]) }} />
          </div>
        )}
        {plan.stand && wheel && <Goods art="piri" sizes="20vw" style={place(boxOf('piri'), Math.max(wheelAt, left + 17.6), floor)} eager />}
        {water && <Goods art={plan.water} sizes="12vw" style={place(water, wall + water[0] - 0.5, low)} eager />}
        {wheel && (
          <div className="cage__wheel" style={{ ...place(boxOf(`wheel-${wheel.version.art}`), wheelAt, floor + m.foot), aspectRatio: `${widthOf(boxOf(`wheel-${wheel.version.art}`))} / ${heightOf(boxOf(`wheel-${wheel.version.art}`))}` }}>
            <Runner wheel={wheel.version.art} species={plan.hamster} always empty={!runs} />
          </div>
        )}
        {tunnel && <Goods art={tunnel} sizes="24vw" style={place(boxOf(tunnel), wall + 3, low - 0.6)} eager />}
        {hide && hideBox && <Goods art={hide.version.art} sizes="24vw" style={place(hideBox, hideAt, deep - 0.7)} eager />}
        {plan.sand && <Goods art="bali-snan" sizes="18vw" style={place(bath, right - bath[2] + 0.6, deep - 1)} eager />}
        {sleeps && <img className="cage__asleep" src={asset(`/art/hamsters/${her.id}-sleep-520.avif`)} width={520} height={339} alt="" style={place(sleepBox, wall + ALONG.bedroom, deep + ALONG.bedroomFloor)} />}
        {!m.turns && wheel && <span className="cage__hit" style={{ left: cm(wheelAt), bottom: cm(floor + m.height - 4) }}>Hits the lid</span>}
      </div>
      {picture('front')}
      {!movedIn && (
        <img
          className="cage__waits"
          {...sideSet(her.id)}
          sizes="14vw"
          alt=""
          style={{ '--low': sideBox(her.id)[1], width: cm(widthOf(sideBox(her.id))), marginRight: cm(-marginOf(her.id)) } as CSSProperties}
        />
      )}
    </div>
  )
}
