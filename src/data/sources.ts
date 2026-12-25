export interface Source {
  who: string
  title: string
  url: string
  /** What this shop takes from it. */
  for: string
}

/** Where the facts in this shop come from. Listed on /about. */
export const SOURCES: Source[] = [
  { who: 'Wood Green', title: 'Hamster Care Guide 2025 (PDF)', url: 'https://woodgreen.org.uk/wp-content/uploads/2025/12/Hamster-Care-Guide-2025.pdf', for: 'Size of the home, gaps between bars, wheel sizes, depth of bedding, sand, cleaning, living alone, what is not safe.' },
  { who: 'Wood Green', title: 'What to feed your hamster', url: 'https://woodgreen.org.uk/pet-advice/hamster/what-to-feed-your-hamster/', for: 'Grams of dry food a day, vegetables and fruit that are safe, and what to leave out.' },
  { who: 'PDSA', title: 'The ideal home for your hamster', url: 'https://www.pdsa.org.uk/pet-help-and-advice/looking-after-your-pet/small-pets/the-ideal-home-for-your-hamster', for: '100 x 50 cm as the least, 25 cm of bedding, wheels of 20 and 30 cm.' },
  { who: 'PDSA', title: 'Your hamster’s diet', url: 'https://www.pdsa.org.uk/pet-help-and-advice/looking-after-your-pet/small-pets/your-hamsters-diet', for: 'A teaspoon or two of fresh food a day, diabetes in Russian dwarfs.' },
  { who: 'RSPCA', title: 'Hamsters', url: 'https://www.rspca.org.uk/adviceandwelfare/pets/rodents/hamsters', for: 'Half her weight in her cheeks, who has to live alone.' },
  { who: 'RSPCA', title: 'What to feed hamsters', url: 'https://www.rspca.org.uk/adviceandwelfare/pets/rodents/hamsters/diet', for: 'No grapes and no rhubarb.' },
  { who: 'Merck Veterinary Manual', title: 'Description and physical characteristics of hamsters', url: 'https://www.merckvetmanual.com/all-other-pets/hamsters/description-and-physical-characteristics-of-hamsters', for: 'Length of a Syrian, and what each kind weighs. It treats both Russian dwarfs, Campbell’s and Winter White, as one.' },
  { who: 'PetMD', title: 'The five most popular hamster breeds', url: 'https://www.petmd.com/exotic/evr_ex_hm_five-most-popular-hamster-breeds', for: 'Length of the four small ones, and the tail of the Chinese hamster.' },
  { who: 'Animal Diversity Web, University of Michigan', title: 'Phodopus campbelli', url: 'https://animaldiversity.org/accounts/Phodopus_campbelli/', for: 'The dark line and the creamy edge in the drawing of the Campbell’s dwarf.' },
  { who: 'Animal Diversity Web, University of Michigan', title: 'Phodopus roborovskii', url: 'https://animaldiversity.org/accounts/Phodopus_roborovskii/', for: 'White spots above the eyes, no stripe, a home in loose sand.' },
  { who: 'R. Gattermann and others, Journal of Zoology, 2001', title: 'Notes on the current distribution and the ecology of wild golden hamsters', url: 'https://doi.org/10.1017/S0952836901000851', for: 'Wild burrows are 36 to 106 cm deep, and one grown hamster lives in each.' },
]
