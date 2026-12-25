import { Icon } from './Icon'

interface Props {
  value: number
  max: number
  name: string
  onChange: (next: number) => void
  /** Below this, minus does nothing. In the bag 0 takes the line out. */
  min?: number
}

export const Stepper = ({ value, max, name, onChange, min = 1 }: Props) => (
  <div className="stepper" role="group" aria-label={`How many ${name}`}>
    <button type="button" onClick={() => onChange(value - 1)} disabled={value <= min} aria-label={`One ${name} less`}>
      <Icon name="minus" size={20} />
    </button>
    <output className="num" aria-live="polite">{value}</output>
    <button type="button" onClick={() => onChange(value + 1)} disabled={value >= max} aria-label={`One ${name} more`}>
      <Icon name="plus" size={20} />
    </button>
  </div>
)
