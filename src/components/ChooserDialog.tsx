import { hamster } from '../lib/hamster'
import { Chooser } from './Chooser'
import { Dialog } from './Dialog'

export const ChooserDialog = ({ open, onClose }: { open: boolean; onClose: () => void }) => (
  <Dialog open={open} onClose={onClose} title="Who lives with you?">
    <h2>Who lives with you?</h2>
    <p className="dialog__lead">Pick her, and every product in the shop is checked for her size.</p>
    <Chooser label="Who lives with you?" />
    <button type="button" className="button" onClick={onClose}>
      {hamster.get() ? 'Done' : 'Decide later'}
    </button>
  </Dialog>
)
