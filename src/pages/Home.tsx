import { type CSSProperties } from 'react'
import { Link } from 'react-router'
import { BurrowRoom } from '../components/BurrowRoom'
import { Chooser } from '../components/Chooser'
import { FrontRoom } from '../components/FrontRoom'
import { RoomArt } from '../components/RoomArt'
import { products, versionOf } from '../data/products'
import { ROOM_IDS } from '../data/rooms'
import { PHONE, WIDE } from '../lib/art'
import { asset } from '../lib/asset'
import { bestVersion } from '../lib/filters'
import { fitOf } from '../lib/fit'
import { hamster, useSpecies } from '../lib/hamster'

/** What the choice changes, in one line. */
function Result() {
  const choice = hamster.use()
  const species = useSpecies()
  if (choice === 'nobody') return <p className="front__result">Good that you ask first. <Link to="/before-you-get-one">What a hamster needs, and what the first month costs</Link></p>
  if (!species) return <p className="front__result">No idea which one? <Link to="/hamsters">Meet all five</Link></p>
  const right = products.filter((p) => fitOf(p, versionOf(p, bestVersion(p, choice)), choice)?.level === 'right').length
  return (
    <p className="front__result">
      <b className="num">{right} of {products.length}</b> things are right for {species.one}. The others say why not. <Link to="/shop?fits=1">See what fits</Link>
    </p>
  )
}

/** The room that is not ready yet leads to the home builder. */
function BuildRoom() {
  const phone = PHONE.build!
  const wide = WIDE.build!
  const [x = 0, y = 0] = wide.at ?? []
  const style = { '--h': phone.h, '--f': phone.floor, '--n': 1, '--N': 1, '--W': wide.w, '--H': wide.h, '--X': x, '--Y': y } as CSSProperties
  return (
    <section className="room room--build room--left" aria-labelledby="room-build" style={style}>
      <div className="room__scene">
        <RoomArt name="build" />
        <i className="room__way" />
        <h2 id="room-build" className="sign">
          <Link to="/home-builder"><b>Build</b> <span>Start here</span></Link>
        </h2>
        <p className="room__text"><Link to="/home-builder">Build her home to scale</Link> and see at once what is missing.</p>
      </div>
    </section>
  )
}

export const Home = () => (
  <div className="burrow-wrap">
    <div className="burrow">
      <section className="front" aria-labelledby="who">
        <div className="front__text">
          <i className="front__way" />
          <h1 id="who">Who lives with&nbsp;you?</h1>
          <p>Pick her, and we check every cage, wheel and seed for her size.</p>
        </div>
        <FrontRoom />
        <Chooser label="Who lives with you?" />
        <div aria-live="polite" className="front__after"><Result /></div>
      </section>
      {ROOM_IDS.map((id) => <BurrowRoom key={id} id={id} />)}
      <BuildRoom />
      {(['night', 'day'] as const).map((mode) => (
        <img key={mode} className={`between way-${mode}`} src={asset(`/art/scene/between-${mode}-1.avif`)} srcSet={`${asset(`/art/scene/between-${mode}-1.avif`)} 1440w, ${asset(`/art/scene/between-${mode}-2.avif`)} 2160w`} sizes="100vw" width={1440} height={770} alt="" loading="lazy" />
      ))}
    </div>
  </div>
)
