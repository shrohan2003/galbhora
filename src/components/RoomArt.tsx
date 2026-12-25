import { PHONE, WIDE } from '../lib/art'
import { asset } from '../lib/asset'

const MODES = ['night', 'day'] as const

interface Props {
  name: string
  /** The wide burrow uses another room here. */
  wideName?: string
  /** The first picture of a page is loaded at once, all others when they come near. */
  first?: boolean
  /** From this window width on, the picture of the wide burrow is used. */
  wideFrom?: number
  /** How wide the room is on the page. */
  sizes?: string
}

/** The painted room behind the things, once for night and once for day. Only the one that is shown gets loaded. */
export function RoomArt({ name, wideName = name, first, wideFrom = 1240, sizes }: Props) {
  const phone = PHONE[name]!
  const wide = WIDE[wideName]
  const [small, large] = wideName === 'stage' ? [760, 1320] : [Math.round(((wide?.w ?? 0) + 3) * 11), Math.round(((wide?.w ?? 0) + 3) * 20)]
  const file = (layout: 'phone' | 'wide', mode: string, size: number) => asset(`/art/rooms/${layout}-${layout === 'wide' ? wideName : name}-${mode}-${size}.avif`)
  return MODES.map((mode) => {
    const eager = first && mode === 'night'
    return (
      <picture key={mode} className={`art art--${mode}`}>
        {wide && <source media={`(min-width: ${wideFrom}px)`} srcSet={`${file('wide', mode, 1)} ${small}w, ${file('wide', mode, 2)} ${large}w`} sizes={sizes ?? `${Math.round(((wide.w + 3) / 144) * 100)}vw`} width={large} height={Math.round((large! * (wide.h + 3.2)) / (wide.w + 3))} />}
        <img
          src={file('phone', mode, 1)}
          srcSet={`${file('phone', mode, 1)} 780w, ${file('phone', mode, 2)} 1170w`}
          sizes={sizes ?? '(min-width: 980px) 33vw, (min-width: 700px) 50vw, 100vw'}
          width={780}
          height={Math.round(20 * (phone.h + 3.2))}
          alt=""
          loading={eager ? 'eager' : 'lazy'}
          fetchPriority={eager ? 'high' : 'auto'}
          decoding={first ? 'sync' : 'async'}
        />
      </picture>
    )
  })
}
