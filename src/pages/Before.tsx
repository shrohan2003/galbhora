import { useState } from 'react'
import { Link } from 'react-router'
import { WhoRow } from '../components/WhoRow'
import { nameOf } from '../data/products'
import { SPECIES, type SpeciesId } from '../data/species'
import { hamsterSet } from '../lib/art'
import { asset } from '../lib/asset'
import { bag, addToBag } from '../lib/bag'
import { everyMonth, firstMonth } from '../lib/cost'
import { chooseHamster } from '../lib/hamster'
import { taka } from '../lib/money'
import { keep } from '../lib/units'

/** Months scratched into the wall, in groups of four and one across. She lives through the bright ones. The pale ones are for the lucky. */
function Tally({ sure, lucky }: { sure: number; lucky: number }) {
  // The hand is not steady: a few small shifts that repeat.
  const shift = [0, 1.1, -0.7, 0.5, -1.2, 0.8]
  const strokes = Array.from({ length: sure + lucky }, (_, i) => {
    const x = Math.floor(i / 5) * 40 + (i % 5) * 7
    const [a, b] = [shift[i % 6]!, shift[(i + 2) % 6]!]
    return i % 5 === 4 ? `M${x - 32 + a} 29l33 ${-15 + b}` : `M${x + a} ${7 + b}q${b} 14 ${-a} ${28 - b}`
  })
  return (
    <svg className="tally" viewBox="-6 0 326 42" aria-hidden="true">
      <path d={strokes.slice(0, sure).join('')} />
      <path d={strokes.slice(sure).join('')} opacity=".45" />
    </svg>
  )
}

const TRUTHS: { title: string; text: string; picture?: string; wide?: boolean }[] = [
  { title: 'Two to three years', text: 'One stroke for each month. It is not long, but all of it depends on you, on school days and on holidays too.' },
  { title: 'Awake when you sleep', text: 'She gets up at about seven in the evening and works until the morning. If you want to play after lunch, get somebody else.', picture: 'scene/moon' },
  { title: 'Not a toy to hold', text: 'Give her two days to settle, then let her come to you. Many hamsters never like to be picked up, and all of them hate it at noon.', picture: 'hamsters/syrian-sleep-520', wide: true },
  { title: 'One is the right number', text: 'Syrian and Chinese hamsters live alone, always. For the dwarfs it is the safe answer. She is not lonely. She is a hamster.', picture: 'hamsters/syrian-sit-0-520' },
  { title: 'A large home', text: 'The floor has to be 100 x 50 cm or more. That is a whole desk. Most cages that are sold for hamsters are much smaller.', picture: 'goods/uthan-420', wide: true },
  { title: 'A vet, before you need one', text: 'Find a vet who treats small animals now, and ask what a visit costs. She hides it when she is ill, so there is no time to look for one later.', picture: 'goods/palki-420', wide: true },
]

export function Before() {
  const [id, setId] = useState<SpeciesId>('syrian')
  const [added, setAdded] = useState(false)
  const first = firstMonth(id)
  const later = everyMonth(id)
  return (
    <div className="before wrap">
      <header className="before__head">
        <h1>Before you get one</h1>
        <span className="before__nest" aria-hidden="true"><img src={asset('/art/scene/nest-night.avif')} width={360} height={231} alt="" /></span>
        <p>We would love to sell you a wheel. But read this first. It is easier not to get a hamster than to give one back.</p>
      </header>

      <ul className="truths">
        {TRUTHS.map(({ title, text, picture, wide }) => (
          <li key={title} className={picture ? undefined : 'truths__first'}>
            <span className={wide ? 'truths__pic truths__pic--wide' : 'truths__pic'} aria-hidden="true">
              {picture ? <img src={asset(`/art/${picture}.avif`)} alt="" loading="lazy" decoding="async" /> : <Tally sure={24} lucky={12} />}
            </span>
            <div><h2>{title}</h2><p>{text}</p></div>
          </li>
        ))}
      </ul>

      <section className="panel cost" aria-labelledby="cost">
        <h2 id="cost">What the first month costs</h2>
        <p>Everything she needs on the first evening, added up from the things in this shop. The hamster is not in it, and neither is the vet.</p>
        <WhoRow label="For which hamster?" value={id} onChange={(next) => { setId(next); setAdded(false) }} />
        <table>
          <tbody>
            {first.lines.map(({ slug, option, product, version, quantity, total }) => (
              <tr key={`${slug}-${option ?? ''}`}>
                <th scope="row">{quantity > 1 && `${quantity} x `}<Link to={`/products/${slug}${option ? `?v=${option}` : ''}`}>{product.name}</Link> <span>{keep(product.what)}{version.option && `, ${nameOf(version.option)}`}</span></th>
                <td className="num">{taka(total)}</td>
              </tr>
            ))}
          </tbody>
          <tfoot>
            <tr><th scope="row">First month, for {SPECIES[id].one}</th><td className="num">{taka(first.total)}</td></tr>
          </tfoot>
        </table>
        <p className="cost__later">Every month after that: about <b className="num">{taka(Math.round(later.total / 50) * 50)}</b>. <span>{later.parts.map((part) => `${part.name} ${taka(part.price)}`).join('. ')}.</span></p>
        <div className="cost__ways">
          <button
            type="button"
            className="button"
            onClick={() => {
              bag.set(first.lines.reduce((lines, line) => addToBag(lines, line, line.quantity), bag.get()))
              chooseHamster(id)
              setAdded(true)
            }}
          >
            All of it into the bag
          </button>
          <Link to="/home-builder" className="link">Change it in the home builder</Link>
        </div>
        <p role="status" className="cost__said">{added && <>In her cheeks, all of it. <Link to="/bag">See the bag</Link></>}</p>
        <img className="cost__her" {...hamsterSet(id, 'sit-2')} sizes="250px" width={520} height={503} alt="" loading="lazy" />
      </section>

      <section className="before__still">
        <h2>Still want one?</h2>
        <p>Good. Set up the home first and let it stand for a day. Ask an animal shelter or a friend whose hamster had babies before you go to a pet shop. Then <Link to="/hamsters">meet the five kinds</Link> and choose the one that fits your evenings.</p>
      </section>
    </div>
  )
}
