import { useEffect, useState, type CSSProperties } from 'react'
import { Goods } from '../components/Goods'
import { RoomArt } from '../components/RoomArt'
import { Tile } from '../components/Tile'
import { WhoRow } from '../components/WhoRow'
import { bySlug } from '../data/products'
import { isSpecies, SPECIES, type SpeciesId } from '../data/species'
import { boxOf, heightOf, sideBox, sideSet, widthOf } from '../lib/art'
import { addToBag, bag, quantityOf } from '../lib/bag'
import { useNow } from '../lib/clock'
import { daysFor, daysText, gramsText, monthlyPrice, runsOut } from '../lib/food'
import { chooseHamster, hamster } from '../lib/hamster'
import { taka } from '../lib/money'
import { lengthOf, marginOf } from '../lib/scale'
import { useUrlState } from '../lib/useUrlState'

interface Bowl {
  species: SpeciesId | undefined
  grams: number
}
const LEAST = 50
const MOST = 2000
const read = (params: URLSearchParams): Bowl => {
  const wanted = params.get('for')
  const grams = Math.round(Number(params.get('g')) / 50) * 50
  return { species: isSpecies(wanted) ? wanted : undefined, grams: params.has('g') && grams >= LEAST && grams <= MOST ? grams : 1000 }
}
const write = ({ species, grams }: Bowl) => new URLSearchParams({ ...(species && { for: species }), g: String(grams) })

/** She and her spoon at the same scale, as wide as the room and a bit more: the handle is in your hand. */
const SPOON = { table: 20, tea: 14 }
function feeding(id: SpeciesId, spoon: keyof typeof SPOON) {
  const [side, box] = [sideBox(id), boxOf(`spoon-${spoon}`)]
  return {
    '--cm': 36 / (lengthOf(id) + SPOON[spoon]),
    '--her-l': -marginOf(id), '--her-b': side[1], '--her-w': widthOf(side),
    '--spoon-l': lengthOf(id) - (widthOf(box) - SPOON[spoon]) / 2, '--spoon-w': widthOf(box), '--spoon-h': heightOf(box), '--mouth': 3.1 * SPECIES[id].unit,
  } as CSSProperties
}

const day = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'long', year: 'numeric' })

export function Food() {
  const [bowl, update] = useUrlState(read, write)
  const [said, setSaid] = useState('')
  const choice = hamster.use()
  const now = useNow()
  const id = bowl.species ?? (choice && choice !== 'nobody' ? choice : 'syrian')
  const her = SPECIES[id]
  const mix = bySlug(her.mix)!
  const days = daysFor(bowl.grams, her)
  const small = id !== 'syrian'
  const dwarf = id === 'campbell' || id === 'winter-white'

  useEffect(() => setSaid(''), [id])

  const spoon = small ? 'tea' : 'table'

  return (
    <div className="food">
      <section className="food__tool" aria-labelledby="spoon">
        <div className="food__room" style={feeding(id, spoon)}>
          <RoomArt name="eat" first wideFrom={9999} sizes="(min-width: 900px) 52vw, (min-width: 760px) 50vw, 100vw" />
          <div data-hers={id}>
            <p className="sign food__sign"><span><b className="num">{gramsText(her.grams)}</b> <small>{her.spoon}</small></span></p>
            <img data-her={id} className="food__her" {...sideSet(id)} sizes="(min-width: 900px) 24vw, 46vw" alt={`${her.name} hamster`} />
            <Goods art={`spoon-${spoon}`} sizes="(min-width: 900px) 30vw, 60vw" className="food__spoon" eager alt={`${her.spoon} of seed mix, at the same scale`} />
          </div>
        </div>

        <div className="food__words">
          <h1 id="spoon">One spoon a day</h1>
          <p>Is the bowl empty in the morning? She has not eaten it. She has moved it.</p>
          <div data-hers={id}>
            <WhoRow label="Who eats?" value={id} onChange={(next) => { update({ species: next }); chooseHamster(next) }} />
            <div className="food__sack">
              <Goods art={her.mix} sizes="58px" eager />
              <div className="slider">
                <label htmlFor="grams">In the sack: <b className="num">{bowl.grams >= 1000 ? `${bowl.grams / 1000} kg` : `${bowl.grams} g`}</b></label>
                <input id="grams" type="range" min={LEAST} max={MOST} step={50} value={bowl.grams} onChange={(event) => update({ grams: Number(event.target.value) })} />
              </div>
            </div>
            <div className="food__answer" role="status">
              <p>It lasts <b className="food__days num">{daysText(days)}</b></p>
              <p>
                That is about <b className="num">{taka(monthlyPrice(mix.price, mix.grams!, her))}</b> a month.{' '}
                <span className={now ? 'food__next' : 'food__next food__later'}>Open it today and buy the next one before <span className="food__date"><b>{now && day.format(runsOut(now, days[0]))}</b>.</span></span>
              </p>
            </div>
            <button
              type="button"
              className="button"
              onClick={() => {
                const before = quantityOf(bag.get(), { slug: mix.slug })
                bag.set(addToBag(bag.get(), { slug: mix.slug }))
                setSaid(quantityOf(bag.get(), { slug: mix.slug }) > before ? `${mix.name} is in her cheeks.` : 'That is all we have.')
              }}
            >
              Add {mix.name} to bag, {taka(mix.price)}
            </button>
            <p className="food__said" role="status">{said}</p>
          </div>
        </div>
      </section>

      <section className="food__fresh wrap">
        <h2>And something fresh</h2>
        <div className="food__lists">
          <div>
            <h3>Most days, a teaspoon</h3>
            <p>Cucumber, carrot, broccoli, peas, green beans, spinach, kale, cabbage, cauliflower without the leaves, parsnip, coriander, mint, basil, dill.</p>
          </div>
          <div>
            <h3>Now and then, as large as her ear</h3>
            <p>Apple without seeds, pear, strawberry, blueberry, banana. {dwarf && 'Go easy on the fruit: small hamsters get diabetes easily. '}One or two mealworms, a bit of boiled egg or plain cooked chicken, a small piece of unsalted walnut or hazelnut.</p>
          </div>
          <div className="food__never">
            <h3>Never</h3>
            <p>Grapes, rhubarb, onion, garlic, leek, chives, lemon, orange, tomato, potato, aubergine, chilli, apple seeds, bitter almonds. Nothing salted, sweet, fried or from a curry. No honey sticks, no dyed chews.</p>
          </div>
        </div>
        <p className="food__tip">Scatter the dry food through the bedding. Looking for it is half of the fun, and it keeps her busy all night. Take out fresh food she has hidden after a day, and give her new water every day. If she suddenly eats less, weigh her and ask a vet.</p>
      </section>

      <section className="wrap food__more">
        <h2>From the Eat room</h2>
        <ul className="tiles tiles--row">{['bati', 'pukur', 'fota', 'kaun', 'poka'].map((slug) => <li key={slug}><Tile product={bySlug(slug)!} level="h3" /></li>)}</ul>
      </section>
    </div>
  )
}
