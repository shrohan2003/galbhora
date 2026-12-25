import type { CSSProperties } from 'react'
import { boxOf, goodsSet, heightOf, widthOf } from '../lib/art'

interface Props {
  art: string
  /** Leave it out when the name stands next to the picture. */
  alt?: string
  sizes: string
  className?: string
  style?: CSSProperties
  eager?: boolean
}

/** One product drawing. Its size in the page always comes from its real size, see lib/art.ts. */
export function Goods({ art, alt = '', sizes, className, style, eager }: Props) {
  const box = boxOf(art)
  return (
    <img
      {...goodsSet(art)}
      sizes={sizes}
      width={420}
      height={Math.round((420 * heightOf(box)) / widthOf(box))}
      alt={alt}
      className={className}
      style={style}
      loading={eager ? 'eager' : 'lazy'}
      decoding="async"
    />
  )
}
