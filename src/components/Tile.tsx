import type { CSSProperties } from 'react'
import { Link } from 'react-router'
import { versionOf, type Product } from '../data/products'
import { saved, toggle } from '../lib/bag'
import { bestVersion, inStock, lowestPrice } from '../lib/filters'
import { fitOf } from '../lib/fit'
import { hamster, useSpecies } from '../lib/hamster'
import { taka } from '../lib/money'
import { marginOf, pair } from '../lib/scale'
import { asset } from '../lib/asset'
import { boxOf, heightOf, sideBox, vw, widthOf } from '../lib/art'
import { keep } from '../lib/units'
import { SPECIES } from '../data/species'
import { FitMark } from './FitMark'
import { Goods } from './Goods'
import { Icon } from './Icon'

const round = (n: number) => Math.round(n * 1000) / 1000
/** Where things stand in the hollow, in units from the lower edge of its picture. */
const FLOOR_LINE = 2.7

/** One product in a small lit hollow. The shadow on the wall is her, at the same scale. */
export function Tile({ product, eager, level = 'h2' }: { product: Product; eager?: boolean; level?: 'h2' | 'h3' }) {
  const choice = hamster.use()
  const species = useSpecies() ?? SPECIES.syrian
  const list = saved.use()
  const version = versionOf(product, bestVersion(product, choice))
  const fit = fitOf(product, version, choice)
  const at = pair(version.art, species.id)
  const side = sideBox(species.id)
  const box = boxOf(version.art)
  const isSaved = list.includes(product.slug)
  const Name = level
  // The hollow is 19.2 units wide: 280 px at most, or a bit less than half of a phone.
  const wide = round(widthOf(box) * at.scale)
  const sizes = `(min-width: 640px) ${Math.ceil((wide / 19.2) * 280)}px, ${vw(wide, 19.2, 46)}`
  const style = {
    '--l': round(9.6 + at.product),
    '--w': wide,
    '--b': round(FLOOR_LINE + box[1] * at.scale),
    '--her-l': round(9.6 + at.hamster - marginOf(species.id) * at.scale),
    '--her-w': round(widthOf(side) * at.scale),
    '--her-h': round(heightOf(side) * at.scale),
    '--her-b': round(FLOOR_LINE + 0.35 + side[1] * at.scale),
    '--her': `url(${asset(`/art/hamsters/${species.id}-side-300.avif`)})`,
  } as CSSProperties
  return (
    <article className={`tile ${inStock(product) ? '' : 'tile--out'}`}>
      <Link to={`/products/${product.slug}`} className="tile__link">
        <span className="tile__niche" style={style}>
          <span data-hers={species.id}>
            <i className="tile__shadow" />
            <Goods art={version.art} sizes={sizes} className="tile__pic" eager={eager} />
          </span>
        </span>
        <Name className="tile__name">{product.name}</Name>
        <span className="tile__what">{keep(product.what)}</span>
        <span className="tile__price num">
          {product.options?.values.some((v) => v.price && v.price !== product.price) && 'from '}
          {taka(lowestPrice(product))}
        </span>
        {inStock(product) ? fit && <FitMark fit={fit} /> : <span className="tile__out">Sold out for now</span>}
      </Link>
      <button type="button" className="heart" aria-pressed={isSaved} aria-label={isSaved ? `Take ${product.name} off your list` : `Save ${product.name}`} onClick={() => saved.set(toggle(list, product.slug))}>
        <Icon name="heart" size={24} fill={isSaved} />
      </button>
    </article>
  )
}
