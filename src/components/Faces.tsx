import type { Product, Version } from '../data/products'
import { whoFits } from '../lib/fit'
import { FitMark } from './FitMark'

/** Who this version is for: all five faces. When the answer is the same for all of them, it is said only once. */
export function Faces({ product, version }: { product: Product; version: Version }) {
  const list = whoFits(product, version)
  const first = list[0]!.fit
  const same = list.every(({ fit }) => fit.short === first.short)
  return (
    <>
      {same && <p className="faces__all">{first.level === 'right' ? 'Right for all five kinds.' : `The same for all five kinds. ${first.text}`}</p>}
      <ul className={same ? 'faces faces--same' : 'faces'}>
        {list.map(({ species, fit }) => (
          <li key={species.id} data-kind={species.id}>
            <i className="face" aria-hidden="true" />
            <b>{species.name}</b>
            {!same && <FitMark fit={fit} />}
          </li>
        ))}
      </ul>
    </>
  )
}
