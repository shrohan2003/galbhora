import type { CSSProperties } from 'react'
import { SPECIES } from '../data/species'
import { heightOf, sideBox, widthOf } from '../lib/art'
import { asset } from '../lib/asset'
import { useSpecies } from '../lib/hamster'
import { lengthOf, marginOf } from '../lib/scale'
import { Icon } from './Icon'

/** How long she is on the wall, in units of the picture. */
const LONG = 12

/** A hollow of the shop with nothing in it but her shadow and one seed. For a list that is empty. */
export function EmptyHollow({ heart }: { heart?: boolean }) {
  const { id } = useSpecies() ?? SPECIES.syrian
  const side = sideBox(id)
  const scale = LONG / lengthOf(id)
  const style = {
    '--her-l': 2.4 - marginOf(id) * scale,
    '--her-b': 3.05 + side[1] * scale,
    '--her-w': widthOf(side) * scale,
    '--her-h': heightOf(side) * scale,
    '--her': `url(${asset(`/art/hamsters/${id}-side-300.avif`)})`,
  } as CSSProperties
  return (
    <div className="hollow" aria-hidden="true">
      <span className="tile__niche" style={style}>
        <i className="tile__shadow" data-hers={id} />
        <img src={asset('/art/scene/seed.avif')} width={120} height={120} alt="" />
      </span>
      {heart && <Icon name="heart" size={34} fill />}
    </div>
  )
}
