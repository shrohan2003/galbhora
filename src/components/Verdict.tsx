import { versionOf, type Product, type Version } from '../data/products'
import { speciesList } from '../data/species'
import { bestVersion } from '../lib/filters'
import { fitOf, type Fit } from '../lib/fit'
import { hamster } from '../lib/hamster'
import { useHydrated } from '../lib/persisted'
import { FitMark } from './FitMark'

const Answer = ({ fit, who }: { fit: Fit; who?: string }) => <p className={`verdict verdict--${fit.level}`} data-for={who}><FitMark fit={fit} long /></p>

/**
 * What the shop says about this product and your hamster.
 * The finished page cannot know who lives with you. So it holds the answers for all five, and CSS shows yours before anything is painted.
 */
export function Verdict({ product, version, onAsk }: { product: Product; version: Version; onAsk: () => void }) {
  const hydrated = useHydrated()
  const choice = hamster.use()
  const fit = fitOf(product, version, choice)
  const question = <p className="verdict"><button type="button" className="link" onClick={onAsk}>Who lives with you?</button> We check whether it fits.</p>

  if (hydrated) return fit ? <Answer fit={fit} /> : question
  return (
    <div className="verdicts">
      {question}
      {speciesList.map(({ id }) => <Answer key={id} who={id} fit={fitOf(product, versionOf(product, bestVersion(product, id)), id)!} />)}
    </div>
  )
}
