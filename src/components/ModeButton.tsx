import { setMode, useMode } from '../lib/mode'
import { Icon } from './Icon'

/** Switches between night (the default) and day. Both labels are there and CSS shows the one for the other mode, so it is right from the first paint on. */
export function ModeButton() {
  const next = useMode() === 'night' ? 'day' : 'night'
  return (
    <button type="button" className="mode" aria-label={`Switch to ${next} mode`} title={`Switch to ${next} mode`} onClick={() => setMode(next)}>
      <span className="mode__day" aria-hidden="true"><Icon name="sun" size={21} /> Day</span>
      <span className="mode__night" aria-hidden="true"><Icon name="moon" size={21} fill /> Night</span>
    </button>
  )
}
