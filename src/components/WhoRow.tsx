import { useId } from 'react'
import { speciesList, type SpeciesId } from '../data/species'

/** The five faces in one row, for tools that need to know who it is about. */
export function WhoRow({ value, onChange, label }: { value: SpeciesId; onChange: (next: SpeciesId) => void; label: string }) {
  const name = useId()
  return (
    <fieldset className="who">
      <legend className="sr">{label}</legend>
      {speciesList.map((species) => (
        <label key={species.id} data-kind={species.id}>
          <input type="radio" name={name} checked={value === species.id} onChange={() => onChange(species.id)} />
          <i className="face" aria-hidden="true" />
          <span>{species.name}</span>
        </label>
      ))}
    </fieldset>
  )
}
