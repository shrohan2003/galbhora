/** A wooden ruler in centimetres. The caller sets how wide it is. */
export function Ruler({ length, step, className = '' }: { length: number; step: number; className?: string }) {
  // Short lines every centimetre as long as they do not run together.
  const small = step > 20 ? 10 : step > 10 ? 5 : 1
  const lines = Array.from({ length: length / small + 1 }, (_, i) => i * small)
  const numbers = Array.from({ length: length / step + 1 }, (_, i) => i * step)
  return (
    <div className={`ruler ${className}`} aria-hidden="true">
      <svg viewBox={`0 0 ${length} 10`} preserveAspectRatio="none">
        <path d={lines.map((x) => `M${x} 0V${x % step === 0 ? 4.6 : x % (step / 2) === 0 ? 3.4 : 2.2}`).join('')} vectorEffect="non-scaling-stroke" />
      </svg>
      {numbers.map((n) => <span key={n} style={{ left: `${(n / length) * 100}%` }}>{n}</span>)}
    </div>
  )
}
