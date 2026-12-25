import { useState } from 'react'
import { Link } from 'react-router'
import { ChooserDialog } from '../components/ChooserDialog'
import { EmptyHollow } from '../components/EmptyHollow'
import { Icon } from '../components/Icon'
import { Tile } from '../components/Tile'
import { products } from '../data/products'
import { ROOMS, roomList } from '../data/rooms'
import { find, NO_FILTERS, readFilters, SORTS, writeFilters, type Sort } from '../lib/filters'
import { hamster, useSpecies } from '../lib/hamster'
import { useUrlState } from '../lib/useUrlState'

export function Shop() {
  const [filters, update] = useUrlState(readFilters, writeFilters)
  const [asking, setAsking] = useState(false)
  const choice = hamster.use()
  const species = useSpecies()
  const list = find(filters, choice)
  const room = filters.room ? ROOMS[filters.room] : undefined
  const filtered = filters.q || filters.room || filters.fits || filters.stock

  return (
    <div className="shop wrap">
      <header className="shop__head">
        <h1>{room ? room.name : 'Everything in the burrow'}</h1>
        <p data-hers={species?.id ?? 'syrian'}>{room ? room.one : <>The shadow on the wall is {species ? species.one : 'a Syrian'}, at the same scale as the thing in front of it.</>}</p>
      </header>

      <form className="finder" role="search" onSubmit={(event) => event.preventDefault()}>
        <label className="finder__search">
          <span className="sr">Search the shop</span>
          <Icon name="search" />
          <input type="search" value={filters.q} onChange={(event) => update({ q: event.target.value })} placeholder="Wheel, sand, seeds …" autoComplete="off" enterKeyHint="search" />
        </label>

        <fieldset className="finder__rooms">
          <legend className="sr">Room</legend>
          {[{ id: '' as const, name: 'All' }, ...roomList].map(({ id, name }) => (
            <label key={id}>
              <input type="radio" name="room" checked={filters.room === id} onChange={() => update({ room: id })} />
              <span>{name}</span>
            </label>
          ))}
        </fieldset>

        <div className="finder__more">
          <p className="finder__count" role="status">
            <b className="num">{list.length}</b> of {products.length} things
          </p>
          <label className="check">
            <input
              type="checkbox"
              checked={filters.fits}
              onChange={(event) => {
                if (!species) setAsking(true)
                update({ fits: event.target.checked })
              }}
            />
            <span>Only what fits her</span>
          </label>
          <label className="check">
            <input type="checkbox" checked={filters.stock} onChange={(event) => update({ stock: event.target.checked })} />
            <span>In stock</span>
          </label>
          <label className="finder__sort">
            <span className="sr">Sort by</span>
            <select value={filters.sort} onChange={(event) => update({ sort: event.target.value as Sort })}>
              {Object.entries(SORTS).map(([id, name]) => <option key={id} value={id}>{name}</option>)}
            </select>
          </label>
        </div>
      </form>

      {filters.fits && !species && <p className="shop__ask"><button type="button" className="link" onClick={() => setAsking(true)}>Tell us who lives with you</button>, or everything fits.</p>}

      {list.length > 0 ? (
        <ul className="tiles">
          {list.map((product, i) => <li key={product.slug}><Tile product={product} eager={i < 4} /></li>)}
        </ul>
      ) : (
        <div className="empty">
          <EmptyHollow />
          <h2>Nothing in this corner.</h2>
          <p>{filters.q ? <>No thing here is called “{filters.q}”. Try “wheel”, “bedding” or “food”.</> : 'Take one filter away and look again.'}</p>
          <button type="button" className="button" onClick={() => update(NO_FILTERS)}>Show everything</button>
        </div>
      )}

      {filtered && list.length > 0 && <button type="button" className="button button--plain shop__all" onClick={() => update(NO_FILTERS)}>Show all {products.length} things</button>}
      <p className="shop__end">Not sure what belongs in a home? <Link to="/home-builder">Build one to scale</Link>, and it tells you what is missing.</p>
      <ChooserDialog open={asking} onClose={() => setAsking(false)} />
    </div>
  )
}
