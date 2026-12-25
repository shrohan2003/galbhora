import type { Fit } from '../lib/fit'
import { keep } from '../lib/units'
import { Icon } from './Icon'

const ICONS = { right: 'right', careful: 'careful', wrong: 'wrong' } as const

/** Leaf green tick, yellow exclamation mark or cross. quiet: a tick stands alone, and only a problem is put into words. */
export const FitMark = ({ fit, long, quiet }: { fit: Fit; long?: boolean; quiet?: boolean }) => (
  <span className={`fit fit--${fit.level}`}>
    <Icon name={ICONS[fit.level]} size={long ? 22 : 15} />
    <span className={quiet && fit.level === 'right' ? 'sr' : undefined}>{long ? keep(fit.text) : fit.short}</span>
  </span>
)
