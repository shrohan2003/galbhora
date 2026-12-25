import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router'
import { ChooserDialog } from '../components/ChooserDialog'
import { Faces } from '../components/Faces'
import { Icon } from '../components/Icon'
import { Stage } from '../components/Stage'
import { Stepper } from '../components/Stepper'
import { Tile } from '../components/Tile'
import { Verdict } from '../components/Verdict'
import { bySlug, inRoom, versionOf, type Product as ProductData } from '../data/products'
import { addToBag, bag, quantityOf, saved, toggle } from '../lib/bag'
import { bestVersion, inStock } from '../lib/filters'
import { fitOf } from '../lib/fit'
import { hamster, useSpecies } from '../lib/hamster'
import { taka } from '../lib/money'
import { keep } from '../lib/units'
import { useUrlState } from '../lib/useUrlState'
import { NotFound } from './NotFound'

/** Something from the same room that she may have and that is there. */
const instead = (product: ProductData, choice: ReturnType<typeof hamster.get>) =>
  inRoom(product.room).find((other) => other !== product && inStock(other) && (fitOf(other, versionOf(other, bestVersion(other, choice)), choice)?.level ?? 'right') === 'right' && other.with.length > 0)

// ?v=21 is the chosen version.
const readVersion = (params: URLSearchParams) => ({ v: params.get('v') ?? '' })
const writeVersion = ({ v }: { v: string }) => new URLSearchParams({ v })

function Page({ product }: { product: ProductData }) {
  const [{ v }, choose] = useUrlState(readVersion, writeVersion)
  const choice = hamster.use()
  const species = useSpecies()
  const lines = bag.use()
  const list = saved.use()
  const [quantity, setQuantity] = useState(1)
  const [together, setTogether] = useState(true)
  const [asking, setAsking] = useState(false)
  const [added, setAdded] = useState(0)

  // As long as nobody chooses, the version that is right for her is shown.
  const version = versionOf(product, v || bestVersion(product, choice))
  const option = version.option?.id
  const fit = fitOf(product, version, choice)
  const inBag = quantityOf(lines, { slug: product.slug, option })
  const left = version.stock - inBag
  const isSaved = list.includes(product.slug)
  const other = version.stock === 0 ? instead(product, choice) : undefined

  useEffect(() => {
    setQuantity(1)
    setAdded(0)
  }, [option])

  const add = () => {
    bag.set(addToBag(bag.get(), { slug: product.slug, option }, quantity))
    setAdded(quantity)
    setQuantity(1)
  }

  return (
    <article className="product">
      <div className="product__top">
        <div className="product__stage">
          <Stage product={product} version={version} species={species} together={together} right={fit?.level !== 'wrong'} />
          <div className="views" role="group" aria-label="View">
            <button type="button" aria-pressed={together} onClick={() => setTogether(true)}>{version.wheel ? 'With her' : 'Next to her'}</button>
            <button type="button" aria-pressed={!together} onClick={() => setTogether(false)}>Close up</button>
            <p>Drawn to scale<span>, in centimetres</span></p>
          </div>
        </div>

        <div className="product__info">
          <div className="product__title">
            <h1>{product.name}</h1>
            <p><span lang="bn">{product.bn}</span>, {product.means}</p>
          </div>
          <div className="product__line">
            <p className="product__what">{keep(product.what)}</p>
            <p className="product__price num">{taka(version.price)}</p>
          </div>

          <Verdict product={product} version={version} onAsk={() => setAsking(true)} />

          {product.options && (
            <fieldset className="options">
              <legend>{product.options.label}</legend>
              {product.options.values.map((value) => (
                <label key={value.id}>
                  <input type="radio" name="option" checked={value.id === option} onChange={() => choose({ v: value.id })} />
                  <span>{value.label}{value.price && value.price !== product.price ? <small className="num"> {taka(value.price)}</small> : null}</span>
                </label>
              ))}
            </fieldset>
          )}

          <div className="buy">
            {version.stock > 0 ? (
              <>
                <Stepper value={Math.min(quantity, Math.max(left, 1))} max={Math.max(left, 1)} name={product.name} onChange={setQuantity} />
                <button type="button" className="button" onClick={add} disabled={left <= 0}>{left <= 0 ? 'All of them are in your bag' : 'Add to bag'}</button>
              </>
            ) : (
              <button type="button" className="button" disabled>Sold out for now</button>
            )}
            <button type="button" className="heart" aria-pressed={isSaved} aria-label={isSaved ? `Take ${product.name} off your list` : `Save ${product.name}`} onClick={() => saved.set(toggle(list, product.slug))}>
              <Icon name="heart" size={26} fill={isSaved} />
            </button>
          </div>
          <p className="buy__note" role="status">
            {added > 0 ? <>In her cheeks: {added} x {product.name}. <Link to="/bag">See the bag</Link></> : other ? <>Until it is back, take <Link to={`/products/${other.slug}`}>{other.name}</Link>.</> : version.stock > 0 && version.stock <= 3 ? `Only ${version.stock} left.` : ''}
          </p>

          <p className="product__text">{keep(product.text)}</p>
          {product.note && <p className="product__note">{keep(product.note)}</p>}
          <dl className="facts">
            <div><dt>Outside</dt><dd className="num">{version.size.join(' x ')} cm</dd></div>
            {product.facts.map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}
          </dl>
        </div>
      </div>

      <div className="wrap product__more">
        <section className="panel" aria-labelledby="who-for">
          <h2 id="who-for">Who it is for</h2>
          <Faces product={product} version={version} />
        </section>
        <section aria-labelledby="with">
          <h2 id="with">Goes well with it</h2>
          <ul className="tiles tiles--few">
            {product.with.map((slug) => bySlug(slug)).filter((p) => !!p).map((p) => <li key={p.slug}><Tile product={p} level="h3" /></li>)}
          </ul>
        </section>
      </div>
      <ChooserDialog open={asking} onClose={() => setAsking(false)} />
    </article>
  )
}

export function Product() {
  const product = bySlug(useParams().slug ?? '')
  // A new product starts with fresh choices, so it gets its own key.
  return product ? <Page key={product.slug} product={product} /> : <NotFound />
}
