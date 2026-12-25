import { isChoice, SPECIES, type Choice, type Species } from '../data/species'
import { createPersisted } from './persisted'

/** The answer to "Who lives with you?". null: not asked yet. The key is also read by the script in index.html. */
export const hamster = createPersisted<Choice | null>('galbhora.hamster', null, (saved) => (isChoice(saved) ? saved : null))

export function chooseHamster(choice: Choice) {
  hamster.set(choice)
  document.documentElement.dataset.hamster = choice
}

/** The chosen species, or undefined for "nobody yet" and before the choice. */
export function useSpecies(): Species | undefined {
  const choice = hamster.use()
  return choice && choice !== 'nobody' ? SPECIES[choice] : undefined
}
