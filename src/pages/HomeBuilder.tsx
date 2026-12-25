import { useRef, useState, type CSSProperties, type ReactNode } from 'react'
import { Link } from 'react-router'
import { BENCH, Cage } from '../components/Cage'
import { Goods } from '../components/Goods'
import { Icon } from '../components/Icon'
import { RoomArt } from '../components/RoomArt'
import { WhoRow } from '../components/WhoRow'
import { nameOf } from '../data/products'
import { SPECIES, isSpecies } from '../data/species'
import { boxOf, heightOf, widthOf } from '../lib/art'
import { addToBag, bag, fill, quantityOf } from '../lib/bag'
import { isAwake, useNow } from '../lib/clock'
import { fitFor } from '../lib/fit'
import { chooseHamster, hamster } from '../lib/hamster'
import { taka } from '../lib/money'
import { BEDDINGS, check, HIDES, HOMES, isRight, maxDepth, measure, MIN_DEPTH, missing, pick, priceOf, putRight, readPlan, shoppingList, TUNNELS, WATERS, WHEELS, writePlan, type Plan } from '../lib/plan'
import { keep } from '../lib/units'
import { useUrlState } from '../lib/useUrlState'

interface State {
  plan: Plan
  /** The address says who the home is for. Otherwise it is for the hamster chosen in the shop. */
  named: boolean
}
const read = (params: URLSearchParams): State => ({ plan: readPlan(params), named: isSpecies(params.get('for')) })
const write = ({ plan }: State) => writePlan(plan)

/** A row of things to choose from, each with its drawing, its price and a mark for this hamster. */
function Options({ title, name, ids, value, plan, onChange, none, children }: { title: string; name: string; ids: string[]; value: string; plan: Plan; onChange: (id: string) => void; none?: string; children?: ReactNode }) {
  return (
    <fieldset className="pickers">
      <legend>{title}</legend>
      <div className="pickers__list">
        {none && (
          <label className="pickers__none">
            <input type="radio" name={name} checked={value === ''} onChange={() => onChange('')} />
            <span>{none}</span>
          </label>
        )}
        {ids.map((id) => {
          const found = pick(id)
          if (!found) return null
          const { product, version } = found
          const box = boxOf(version.art)
          const fit = fitFor(product, version, SPECIES[plan.hamster])
          return (
            <label key={id} className="picker">
              <input type="radio" name={name} checked={value === id} onChange={() => onChange(id)} />
              <span className="picker__box">
                <span className="picker__pic"><Goods art={version.art} sizes="50px" style={widthOf(box) > heightOf(box) ? { width: '100%' } : { height: '100%', width: 'auto' }} /></span>
                <span className="picker__words">
                  <b>{product.name}{version.option && <> <span>{nameOf(version.option)}</span></>}</b>
                  <small className="num">{taka(version.price)}</small>
                </span>
                {fit.level === 'wrong' && <span className="picker__wrong" title={fit.short}><Icon name="wrong" size={15} /><span className="sr">{fit.short}</span></span>}
              </span>
            </label>
          )
        })}
      </div>
      {children}
    </fieldset>
  )
}

export function HomeBuilder() {
  const [state, update] = useUrlState(read, write)
  const [said, setSaid] = useState('')
  const [shared, setShared] = useState('')
  const checks = useRef<HTMLElement>(null)
  const choice = hamster.use()
  const now = useNow()

  const plan: Plan = state.named ? state.plan : { ...state.plan, hamster: isSpecies(choice) ? choice : state.plan.hamster }
  const change = (part: Partial<Plan>) => {
    setSaid('')
    setShared('')
    update({ plan: { ...plan, ...part }, named: true })
  }

  const her = SPECIES[plan.hamster]
  const m = measure(plan)
  const list = check(plan)
  const open = missing(plan)
  const right = isRight(plan)
  const lines = fill(shoppingList(plan))
  const total = lines.reduce((sum, line) => sum + line.total, 0)
  const awake = !now || isAwake(now.getHours())
  const most = maxDepth(plan)

  const buy = () => {
    const before = bag.get()
    const after = lines.reduce((all, line) => addToBag(all, line, line.quantity), before)
    bag.set(after)
    const short = lines.filter((line) => quantityOf(after, line) - quantityOf(before, line) < line.quantity).map((line) => line.product.name)
    setSaid(short.length ? `In her cheeks. We do not have enough of: ${short.join(', ')}.` : 'All of it is in her cheeks.')
  }

  const share = async () => {
    const url = `${location.origin}${location.pathname}?${writePlan(plan)}`
    try {
      if (navigator.share && matchMedia('(pointer: coarse)').matches) await navigator.share({ title: 'A hamster home from Galbhora', url })
      else {
        await navigator.clipboard.writeText(url)
        setShared('Link copied. Whoever opens it sees exactly this home.')
      }
    } catch (error) {
      // Closing the share sheet is not a mistake. A blocked clipboard is: then the link is shown to copy by hand.
      if (!(error instanceof DOMException && error.name === 'AbortError')) setShared(url)
    }
  }

  return (
    <div className="builder">
      <h1 className="builder__title">Build a home</h1>

      <div className="builder__view">
        <div className="bench" role="img" aria-label={`${her.name} home, cut open: ${pick(plan.home)?.product.name}, ${m.deep} cm of bedding on the digging side and ${m.low} cm under the wheel. ${right ? 'Everything is right and she has moved in.' : `${open.length} things to put right.`}`}>
          <RoomArt name="bench" wideName="stage" first wideFrom={900} sizes="(min-width: 900px) 58vw, (min-width: 760px) 52vw, 100vw" />
          <div className="bench__top" data-hers={plan.hamster} style={{ '--bench': BENCH } as CSSProperties}>
            <Cage plan={plan} awake={awake} movedIn={right} />
          </div>
        </div>
        <div className="builder__state" data-hers={plan.hamster}>
          <p role="status">
            {right ? <><Icon name="right" size={22} /> <b>All right.</b> She has moved in.</> : <><Icon name="careful" size={22} /> <b className="num">{open.length} {open.length === 1 ? 'thing' : 'things'}</b> to put right.</>}
          </p>
          {right ? <button type="button" className="button button--small" onClick={buy}><span>Into the bag, <span className="num">{taka(total)}</span></span></button> : <button type="button" className="button button--small button--plain" onClick={() => checks.current?.scrollIntoView({ block: 'start' })}>Show me</button>}
        </div>
        <p className="builder__said" role="status">{said && <>{said} <Link to="/bag">See the bag</Link></>}</p>
      </div>

      <form className="builder__parts" data-hers={plan.hamster} onSubmit={(event) => event.preventDefault()}>
        <WhoRow label="Who moves in?" value={plan.hamster} onChange={(next) => { chooseHamster(next); change({ hamster: next }) }} />

        <Options title="Home" name="home" ids={HOMES} value={plan.home} plan={plan} onChange={(home) => change({ home })} />

        <fieldset className="pickers">
          <legend>How deep she can dig</legend>
          <div className="slider slider--depth">
            <label htmlFor="depth"><b className="num">{m.deep} cm</b> of bedding on her digging side</label>
            <input id="depth" type="range" min={MIN_DEPTH} max={most} step={1} value={m.deep} onChange={(event) => change({ depth: Number(event.target.value) })} />
            <p className="num">{m.litres} litres now, about {m.litresLater} at each change. {m.deep < 15 ? 'Her tunnels fall in.' : m.deep < 25 ? 'She can hide. To dig she needs 25 cm.' : 'Deep enough for a burrow.'}</p>
          </div>
        </fieldset>
        <Options title="Bedding" name="bedding" ids={BEDDINGS} value={plan.bedding} plan={plan} onChange={(bedding) => change({ bedding })} />

        <Options title="Wheel" name="wheel" ids={WHEELS} value={plan.wheel} plan={plan} onChange={(wheel) => change({ wheel })} none="No wheel">
          <label className="check">
            <input type="checkbox" checked={plan.stand} disabled={!plan.wheel} onChange={(event) => change({ stand: event.target.checked })} />
            <span>On a platform, 15 cm high, {taka(priceOf('piri'))}</span>
          </label>
          {plan.wheel && <p className="pickers__hint num">{m.turns ? `Bedding on the wheel side: up to ${Math.max(0, Math.floor(m.limit))} cm, so that it still turns.` : `It hits the lid. ${plan.stand ? 'Take the platform away' : 'Take a smaller wheel'} or a higher home.`}</p>}
        </Options>

        <Options title="A place to sleep" name="hide" ids={HIDES} value={plan.hide} plan={plan} onChange={(hide) => change({ hide })} none="None" />
        <Options title="Water" name="water" ids={WATERS} value={plan.water} plan={plan} onChange={(water) => change({ water })} none="None" />
        <fieldset className="pickers">
          <legend>Bath</legend>
          <label className="check">
            <input type="checkbox" checked={plan.sand} onChange={(event) => change({ sand: event.target.checked })} />
            <span>Sand bath with 3 kg of sand, {taka(priceOf('bali-snan', 'bali'))}</span>
          </label>
        </fieldset>
        <Options title="A first tunnel" name="tunnel" ids={TUNNELS} value={plan.tunnel} plan={plan} onChange={(tunnel) => change({ tunnel })} none="None" />
      </form>

      <section className="panel builder__checks" data-hers={plan.hamster} ref={checks} aria-labelledby="checks">
        <h2 id="checks">{right ? `Right for ${her.one}` : 'Still to put right'}</h2>
        <ul>
          {[...list].sort((a, b) => Number(a.state === 'good') - Number(b.state === 'good')).map((c) => (
            <li key={c.id} className={`check-${c.state}`}>
              <Icon name={c.state === 'good' ? 'right' : c.state === 'nearly' ? 'careful' : 'wrong'} size={19} />
              <p>{keep(c.text)}{c.todo && <b> {keep(c.todo)}.</b>}</p>
            </li>
          ))}
        </ul>
        {!right && <button type="button" className="button" onClick={() => change(putRight(plan))}>Put it right for me</button>}
      </section>

      <section className="panel builder__list" aria-labelledby="list">
        <h2 id="list">What is in it</h2>
        <table>
          <tbody>
            {lines.map(({ slug, option, product, version, quantity, total: sum }) => (
              <tr key={`${slug}-${option ?? ''}`}>
                <th scope="row">{quantity > 1 && `${quantity} x `}<Link to={`/products/${slug}${option ? `?v=${option}` : ''}`}>{product.name}</Link>{version.option && `, ${nameOf(version.option)}`}</th>
                <td className="num">{taka(sum)}</td>
              </tr>
            ))}
          </tbody>
          <tfoot><tr><th scope="row">Together</th><td className="num">{taka(total)}</td></tr></tfoot>
        </table>
        <div className="builder__ways">
          <button type="button" className="button" onClick={buy}>All of it into the bag</button>
          <button type="button" className="button button--plain" onClick={share}><Icon name="share" size={20} /> Share this home</button>
        </div>
        <p role="status" className="builder__shared">{shared || said}</p>
      </section>
    </div>
  )
}
