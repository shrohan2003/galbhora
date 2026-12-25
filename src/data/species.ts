export const SPECIES_IDS = ['syrian', 'campbell', 'winter-white', 'roborovski', 'chinese'] as const
export type SpeciesId = (typeof SPECIES_IDS)[number]
/** What the visitor can answer to "Who lives with you?" */
export type Choice = SpeciesId | 'nobody'

export interface Species {
  id: SpeciesId
  name: string
  /** For sentences: "Right for a Syrian". */
  one: string
  latin: string
  /** The drawings share one size. This is how many centimetres one drawn unit is for this kind. */
  unit: number
  length: string
  weight: string
  /** Smallest wheel in cm (diameter). */
  wheel: number
  /** Least height of the home in cm. The floor is 100 x 50 cm for all five. */
  height: number
  /** Widest safe gap between bars in cm. */
  bars: number
  /** Narrowest door in cm that lets her through with full cheeks. */
  door: number
  /** Dry food for one day, in grams. */
  grams: [least: number, most: number]
  spoon: string
  mix: 'boro-bhoj' | 'chhoto-bhoj'
  company: string
  temper: string
  know: string
}

export const FLOOR = { w: 100, d: 50 }

export const SPECIES: Record<SpeciesId, Species> = {
  syrian: {
    id: 'syrian', name: 'Syrian', one: 'a Syrian', latin: 'Mesocricetus auratus', unit: 1,
    length: '15 to 20 cm', weight: '110 to 140 g',
    wheel: 30, height: 50, bars: 1, door: 7, grams: [10, 10], spoon: 'one tablespoon', mix: 'boro-bhoj',
    company: 'Alone, always. Two Syrians in one home fight, and it ends badly.',
    temper: 'The biggest and the calmest. With patience most of them learn to walk onto your hand.',
    know: 'She can carry up to half her own weight in her cheeks.',
  },
  campbell: {
    id: 'campbell', name: 'Campbell’s', one: 'a Campbell’s dwarf', latin: 'Phodopus campbelli', unit: 0.7,
    length: 'up to 10 cm', weight: '35 to 50 g',
    wheel: 20, height: 40, bars: 0.7, door: 5, grams: [5, 8], spoon: 'one teaspoon', mix: 'chhoto-bhoj',
    company: 'Alone is the safe answer. Pairs can live well for months and then fight in one night.',
    temper: 'Quick, curious and sure that the home is hers. Move slowly and sit on the floor when you hold her.',
    know: 'Look for the thin dark line down her back and the creamy edge above the pale belly.',
  },
  'winter-white': {
    id: 'winter-white', name: 'Winter White', one: 'a Winter White', latin: 'Phodopus sungorus', unit: 0.65,
    length: '8 to 10 cm', weight: '35 to 50 g',
    wheel: 20, height: 40, bars: 0.7, door: 5, grams: [5, 8], spoon: 'one teaspoon', mix: 'chhoto-bhoj',
    company: 'Alone is the safe answer, as for every dwarf.',
    temper: 'Round, soft and mostly good-natured. She likes to know what comes next, so feed her at the same hour.',
    know: 'Her coat can turn white when the days get short. Indoors, under lamps, it often does not.',
  },
  roborovski: {
    id: 'roborovski', name: 'Roborovski', one: 'a Roborovski', latin: 'Phodopus roborovskii', unit: 0.37,
    length: '4 to 5 cm', weight: '20 to 30 g',
    wheel: 20, height: 40, bars: 0.7, door: 5, grams: [5, 8], spoon: 'one teaspoon', mix: 'chhoto-bhoj',
    company: 'Alone is the safe answer, as for every dwarf.',
    temper: 'The smallest and the fastest. A hamster to watch, not to hold.',
    know: 'She comes from sandy half-deserts. Give her a large sand bath, she will use it every night.',
  },
  chinese: {
    id: 'chinese', name: 'Chinese', one: 'a Chinese hamster', latin: 'Cricetulus griseus', unit: 0.69,
    length: '10 to 12 cm, and up to 2.5 cm of tail', weight: '40 to 60 g',
    wheel: 30, height: 50, bars: 1, door: 5, grams: [5, 8], spoon: 'one teaspoon', mix: 'chhoto-bhoj',
    company: 'Alone, always.',
    temper: 'Slim, shy at first and a good climber. Keep the way down short.',
    know: 'The only one of the five with a tail you notice.',
  },
}

export const speciesList = SPECIES_IDS.map((id) => SPECIES[id])
export const isSpecies = (value: unknown): value is SpeciesId => SPECIES_IDS.includes(value as SpeciesId)
export const isChoice = (value: unknown): value is Choice => value === 'nobody' || isSpecies(value)
