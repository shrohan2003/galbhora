import type { CSSProperties } from 'react'
import { Link } from 'react-router'
import { RoomArt } from '../components/RoomArt'
import { Ruler } from '../components/Ruler'
import { PHOTOS } from '../data/photos'
import { FLOOR, SPECIES, speciesList, type Species, type SpeciesId } from '../data/species'
import { sideBox, sideSet, widthOf } from '../lib/art'
import { asset } from '../lib/asset'
import { chooseHamster, hamster } from '../lib/hamster'
import { lengthOf, lineUp, marginOf } from '../lib/scale'

/** The largest first. On a phone the two long ones stand on the lower shelf. */
const ROW: SpeciesId[] = ['syrian', 'chinese', 'campbell', 'winter-white', 'roborovski']
const LOWER = ROW.slice(0, 2)
const UPPER = ROW.slice(2)
/** The shelves as they are painted (art/rooms.py), in units of the scene. */
const SHELF = {
  lower: { left: 2.4, top: 8.3, width: 34.2 },
  upper: { left: 3.7, top: 22, width: 31.6 },
  wide: { left: 5.5, top: 8.3, width: 101 },
}
/** How many units one centimetre is. */
const CM = { phone: 1.12, wide: 1.6 }
const RULER = 20

/** Where she stands on the phone (p) and on the long shelf (w), and how large her drawing is. Used in pages.css. */
function spot(id: SpeciesId) {
  const [list, shelf] = LOWER.includes(id) ? [LOWER, SHELF.lower] : [UPPER, SHELF.upper]
  const side = sideBox(id)
  return {
    '--px': shelf.left + lineUp(list, shelf.width, CM.phone)[list.indexOf(id)]!, '--py': shelf.top,
    '--wx': SHELF.wide.left + lineUp(ROW, SHELF.wide.width, CM.wide)[ROW.indexOf(id)]!, '--wy': SHELF.wide.top,
    '--long': lengthOf(id), '--margin': marginOf(id), '--w': widthOf(side), '--low': side[1],
  } as CSSProperties
}

/** All five on one shelf, drawn at the same scale, with a ruler below. */
const Row = () => (
  <div className="row" style={{ '--p-cm': CM.phone, '--w-cm': CM.wide, '--ruler': RULER } as CSSProperties}>
    <RoomArt name="row" first wideFrom={700} sizes="100vw" />
    <ul>
      {ROW.map((id) => (
        <li key={id} style={spot(id)}>
          <a href={`#${id}`} data-kind={id}>
            <img {...sideSet(id)} sizes="(min-width: 700px) 28vw, 56vw" alt="" />
            <span>{SPECIES[id].name}</span>
          </a>
        </li>
      ))}
    </ul>
    <Ruler length={RULER} step={5} />
  </div>
)

function Kind({ species }: { species: Species }) {
  const choice = hamster.use()
  const photo = PHOTOS[species.id]
  const src = (width: number) => asset(`/photos/${species.id}-${width}.avif`)
  return (
    <section className="kind" id={species.id} aria-labelledby={`${species.id}-name`}>
      <figure className="print">
        <img src={src(480)} srcSet={`${src(480)} 480w, ${src(960)} 960w`} sizes="(min-width: 900px) 400px, (min-width: 700px) 44vw, 88vw" width={480} height={360} alt={`${species.name} hamster`} loading="lazy" decoding="async" />
        <figcaption>Photo: <a href={photo.page} target="_blank" rel="noopener">{photo.by}</a>, {photo.licence}</figcaption>
      </figure>
      <div>
        <h2 id={`${species.id}-name`}>{species.name}</h2>
        <p className="kind__latin"><i lang="la">{species.latin}</i></p>
        <p className="kind__temper">{species.temper} {species.know}</p>
        <dl className="facts">
          <div><dt>Size</dt><dd className="num">{species.length}, {species.weight}</dd></div>
          <div><dt>Home</dt><dd className="num">{FLOOR.w} x {FLOOR.d} cm or more, {species.height} cm high, gaps of {species.bars * 10} mm at most</dd></div>
          <div><dt>Wheel</dt><dd className="num">{species.wheel} cm or more</dd></div>
          <div><dt>Company</dt><dd>{species.company}</dd></div>
        </dl>
        <p className="kind__ways">
          <button type="button" className="button button--small" aria-pressed={choice === species.id} onClick={() => chooseHamster(species.id)}>{choice === species.id ? 'She lives with you' : 'She lives with me'}</button>
          <Link to="/shop?fits=1" className="link" onClick={() => chooseHamster(species.id)}>See what fits her</Link>
        </p>
      </div>
    </section>
  )
}

export const Hamsters = () => (
  <div className="hamsters">
    <header className="wrap hamsters__head">
      <h1>The five hamsters</h1>
      <p>All at the same scale. The smallest one weighs about as much as five sheets of paper.</p>
    </header>
    <Row />
    <div className="wrap kinds">
      {speciesList.map((species) => <Kind key={species.id} species={species} />)}
    </div>
    <p className="wrap hamsters__end">No hamster yet? <Link to="/before-you-get-one">Read this first.</Link> It takes three minutes, and she stays for up to three years.</p>
  </div>
)
