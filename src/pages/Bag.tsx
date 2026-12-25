import { Link } from 'react-router'
import { BigFace } from '../components/BigFace'
import { FitMark } from '../components/FitMark'
import { Goods } from '../components/Goods'
import { Stepper } from '../components/Stepper'
import { Totals } from '../components/Totals'
import { nameOf } from '../data/products'
import { bag, CHEEK_WORDS, cheekStep, fill, pieces, setQuantity } from '../lib/bag'
import { fitOf } from '../lib/fit'
import { boxOf, heightOf, widthOf } from '../lib/art'
import { hamster } from '../lib/hamster'
import { taka } from '../lib/money'
import { keep } from '../lib/units'

export function Bag() {
  const lines = bag.use()
  const choice = hamster.use()
  const count = pieces(lines)
  const step = cheekStep(count)

  if (count === 0) {
    return (
      <div className="empty empty--bag">
        <BigFace step={0} count={0} />
        <h1>{CHEEK_WORDS[0]}</h1>
        <p>Put something in and watch her face.</p>
        <p className="empty__ways"><Link to="/shop" className="button">Fill them</Link> <Link to="/home-builder" className="button button--plain">Build a home first</Link></p>
      </div>
    )
  }

  return (
    <div className="bagpage wrap">
      <header className="bagpage__head">
        <BigFace step={step} count={count} />
        <h1>{CHEEK_WORDS[step]}</h1>
        <p role="status"><b className="num">{count}</b> {count === 1 ? 'thing' : 'things'} in the bag</p>
      </header>

      <ul className="lines">
        {fill(lines).map(({ product, version, option, quantity, total, slug }) => {
          const fit = fitOf(product, version, choice)
          const box = boxOf(version.art)
          return (
            <li key={`${slug}-${option ?? ''}`} className="line">
              <Link to={`/products/${slug}${option ? `?v=${option}` : ''}`} className="line__pic" tabIndex={-1} aria-hidden="true">
                <Goods art={version.art} sizes="90px" style={widthOf(box) > heightOf(box) ? { width: '100%' } : { height: '100%', width: 'auto' }} />
              </Link>
              <div className="line__words">
                <h2><Link to={`/products/${slug}${option ? `?v=${option}` : ''}`}>{product.name}</Link></h2>
                <p>{keep(product.what)}{version.option && `, ${nameOf(version.option)}`}</p>
              </div>
              {fit && fit.level !== 'right' && <p className="line__note"><FitMark fit={fit} long /></p>}
              <p className="line__price num">{taka(total)}</p>
              <div className="line__count">
                <Stepper value={quantity} max={version.stock} min={0} name={product.name} onChange={(next) => bag.set(setQuantity(lines, { slug, option }, next))} />
                <button type="button" className="link" onClick={() => bag.set(setQuantity(lines, { slug, option }, 0))} aria-label={`Take out ${product.name}`}>Take out</button>
                {quantity >= version.stock && <small>That is all we have.</small>}
              </div>
            </li>
          )
        })}
      </ul>

      <section className="panel bagpage__sum" aria-label="Total">
        <Totals />
        <Link to="/checkout" className="button">Go to checkout</Link>
        <p className="small">You pay when it arrives.</p>
      </section>
    </div>
  )
}
