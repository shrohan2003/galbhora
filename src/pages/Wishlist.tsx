import { Link } from 'react-router'
import { EmptyHollow } from '../components/EmptyHollow'
import { Tile } from '../components/Tile'
import { bySlug } from '../data/products'
import { saved } from '../lib/bag'

export function Wishlist() {
  const list = saved.use().map((slug) => bySlug(slug)).filter((product) => !!product)

  if (list.length === 0) {
    return (
      <div className="empty empty--saved">
        <EmptyHollow heart />
        <h1>Nothing saved yet</h1>
        <p>Press the heart on a thing you like. It waits here, in this browser, until you come back.</p>
        <p className="empty__ways"><Link to="/shop" className="button">Look around</Link></p>
      </div>
    )
  }

  return (
    <div className="shop wrap">
      <header className="shop__head">
        <h1>Saved for later</h1>
        <p>Kept in this browser, the way she keeps seeds: for bad times.</p>
      </header>
      <ul className="tiles">{list.map((product) => <li key={product.slug}><Tile product={product} /></li>)}</ul>
    </div>
  )
}
