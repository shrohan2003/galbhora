import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router'
import { bag, pieces } from '../lib/bag'

/** The bag: a hamster looks over the edge and her cheeks fill up. The picture is chosen in CSS by data-cheeks and data-hamster. */
export function BagFace({ className = '' }: { className?: string }) {
  const count = pieces(bag.use())
  const before = useRef(count)
  const [puff, setPuff] = useState(0)

  useEffect(() => {
    if (count > before.current) setPuff((n) => n + 1)
    before.current = count
  }, [count])

  return (
    <Link to="/bag" className={`bagface ${className}`} aria-label={count === 0 ? 'Bag. Cheeks empty.' : `Bag, ${count} ${count === 1 ? 'thing' : 'things'}`}>
      <span key={puff} className={puff ? 'bagface__art bagface__art--puff' : 'bagface__art'} aria-hidden="true" />
      <span className="bagface__word" aria-hidden="true">Bag</span>{' '}
      {count > 0 && <b className="bagface__count num" aria-hidden="true">{count}</b>}
    </Link>
  )
}
