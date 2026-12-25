import { useNavigate } from 'react-router'
import { PORTFOLIO_CONTACT } from '../data/site'
import { asset } from '../lib/asset'
import { useSpecies } from '../lib/hamster'
import { Dialog } from './Dialog'

/** Shown when the last button of the checkout is pressed. Nothing is ordered, saved or sent. */
export function TemplateMessage({ open, onClose }: { open: boolean; onClose: () => void }) {
  const navigate = useNavigate()
  const species = useSpecies()?.id ?? 'syrian'
  return (
    <Dialog open={open} onClose={onClose} title="This is just a template" className="message">
      <img className="message__her" src={asset(`/art/hamsters/${species}-sit-2-520.avif`)} width={520} height={503} alt="" />
      <h2>This is just a template. You can have one made for your company.</h2>
      <p>No order was placed. What you typed was not saved and not sent, and she has put everything back on the shelves.</p>
      <div className="message__ways">
        <a className="button" href={PORTFOLIO_CONTACT} target="_blank" rel="noopener">Ask for one of your own</a>
        <button type="button" className="button button--plain" onClick={() => { onClose(); navigate('/shop') }}>Go on browsing</button>
      </div>
    </Dialog>
  )
}
