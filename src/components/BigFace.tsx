import { asset } from '../lib/asset'
import { useSpecies } from '../lib/hamster'

/** Her face in a lit hole, large. step is how full her cheeks are, 0 to 5. */
export function BigFace({ step, count }: { step: number; count: number }) {
  const species = useSpecies()?.id ?? 'syrian'
  return (
    <div className="bigface" aria-hidden="true">
      <img data-her={species} key={`${species}-${count}`} src={asset(`/art/hamsters/${species}-peek-${step}.avif`)} width={640} height={411} alt="" fetchPriority="high" />
    </div>
  )
}
