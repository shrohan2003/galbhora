import { useId } from 'react'
import { speciesList, type Choice } from '../data/species'
import { chooseHamster, hamster } from '../lib/hamster'

const HOLES: { id: Choice; name: string }[] = [...speciesList.map(({ id, name }) => ({ id, name })), { id: 'nobody', name: 'Nobody yet' }]

/** Six holes in the earth. Five of them look back at you. */
export function Chooser({ label, onChoose }: { label: string; onChoose?: (choice: Choice) => void }) {
  const choice = hamster.use()
  const name = useId()
  return (
    <fieldset className="chooser">
      <legend className="sr">{label}</legend>
      {HOLES.map((hole) => (
        <label key={hole.id} className="hole" data-kind={hole.id}>
          <input
            type="radio"
            name={name}
            value={hole.id}
            checked={choice === hole.id}
            onChange={() => {
              chooseHamster(hole.id)
              onChoose?.(hole.id)
            }}
          />
          <span className="hole__art" aria-hidden="true">
            <span className="hole__who" />
          </span>
          <span className="hole__name">{hole.name}</span>
        </label>
      ))}
    </fieldset>
  )
}
