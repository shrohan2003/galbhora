import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { Link } from 'react-router'
import type { SpeciesId } from '../data/species'
import { SPECIES } from '../data/species'
import { hamsterSet } from '../lib/art'
import { asset } from '../lib/asset'
import { isAwake, useNow } from '../lib/clock'
import { hamster } from '../lib/hamster'
import { RoomArt } from './RoomArt'

const LOOKS = ['sit-0', 'sit-1', 'sit-2'] as const
const SIZES = '(min-width: 1240px) 20vw, (min-width: 700px) 30vw, 60vw'

/** The room under the entrance. She sits here in the evening and at night, and sleeps here by day. */
export function FrontRoom() {
  const choice = hamster.use()
  const now = useNow()
  const [look, setLook] = useState(0)
  const [woken, setWoken] = useState(false)
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined)
  const kind: SpeciesId = choice && choice !== 'nobody' ? choice : 'syrian'
  const awake = !now || isAwake(now.getHours())

  useEffect(() => () => clearTimeout(timer.current), [])

  const tap = () => {
    if (awake) return setLook((n) => (n + 1) % LOOKS.length)
    setWoken(true)
    clearTimeout(timer.current)
    timer.current = setTimeout(() => setWoken(false), 4000)
  }

  const nobody = choice === 'nobody'
  return (
    <div className="front__room" data-woken={woken || undefined} data-nobody={nobody || undefined}>
      <RoomArt name="front" first />
      <img className="her__nest" src={asset('/art/scene/nest-night.avif')} width={360} height={231} alt="" loading="lazy" />
      <button type="button" className="her" onClick={tap} aria-label={awake ? `${SPECIES[kind].name} hamster with a sunflower seed. Let her put it into her cheeks` : `${SPECIES[kind].name} hamster, asleep. Wake her`}>
        <img data-her={kind} className="her__sits" {...hamsterSet(kind, woken ? 'sit-2' : LOOKS[look]!)} sizes={SIZES} width={520} height={503} alt="" fetchPriority="high" />
        <img data-her={kind} className="her__sleeps" {...hamsterSet(kind, 'sleep')} sizes={SIZES} width={520} height={339} alt="" loading="lazy" />
        <i className="her__blink" data-hers={kind} style={{ '--blink': `url(${asset(`/art/hamsters/${kind}-blink.avif`)})` } as CSSProperties} />
      </button>
      <p className="front__sign" role="status">
        {nobody ? (
          <span>Nobody lives here yet. <Link to="/before-you-get-one">Read this before you get one</Link></span>
        ) : (
          <span>{woken ? 'You woke her. She will remember this.' : 'Asleep until about 19:00. You can still shop, quietly.'}</span>
        )}
      </p>
    </div>
  )
}
