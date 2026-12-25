import { useId, useState } from 'react'
import { bag, DELIVERY, totals, type Zone } from '../lib/bag'
import { taka } from '../lib/money'

/** Remembered while the visitor goes from the bag to the checkout, and only there. */
let lastZone: Zone = 'dhaka'

export function useZone() {
  const [zone, setZone] = useState<Zone>(lastZone)
  return [
    zone,
    (next: Zone) => {
      lastZone = next
      setZone(next)
    },
  ] as const
}

export function Totals() {
  const [zone, setZone] = useZone()
  const name = useId()
  const sum = totals(bag.use(), zone)
  return (
    <div className="totals">
      <fieldset className="zones">
        <legend>Where do you live?</legend>
        {(Object.keys(DELIVERY) as Zone[]).map((id) => (
          <label key={id}>
            <input type="radio" name={name} checked={zone === id} onChange={() => setZone(id)} />
            <span><b>{DELIVERY[id].name}</b> {DELIVERY[id].time}</span>
          </label>
        ))}
      </fieldset>
      <dl className="num">
        <div><dt>Things</dt><dd>{taka(sum.subtotal)}</dd></div>
        <div><dt>{sum.van ? 'Delivery by van' : 'Delivery'}</dt><dd>{sum.delivery ? taka(sum.delivery) : 'Free'}</dd></div>
        <div className="totals__all"><dt>Total</dt><dd>{taka(sum.total)}</dd></div>
      </dl>
      {sum.van && <p className="small">A home does not fit on a motorcycle, so it comes by van. Everything else rides along for nothing.</p>}
      {sum.untilFree > 0 && <p className="small">{taka(sum.untilFree)} more and delivery is free.</p>}
    </div>
  )
}
