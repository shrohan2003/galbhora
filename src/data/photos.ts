import type { SpeciesId } from './species'

export interface Photo {
  title: string
  page: string
  by: string
  licence: string
  licenceUrl: string
}

/** One real photo for each kind. Also listed in PHOTOS.md. */
export const PHOTOS: Record<SpeciesId, Photo> = {
  syrian: { title: 'Syrian Hamster Mid-grooming', page: 'https://commons.wikimedia.org/wiki/File:Syrian_Hamster_Mid-grooming.jpg', by: 'John Stockla', licence: 'CC BY-SA 4.0', licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0/' },
  campbell: { title: 'Dwarf campbell hamster male 2012', page: 'https://commons.wikimedia.org/wiki/File:Dwarf_campbell_hamster_male_2012.jpg', by: 'Alexander theo redgrave', licence: 'CC BY-SA 3.0', licenceUrl: 'https://creativecommons.org/licenses/by-sa/3.0/' },
  'winter-white': { title: 'Phodopus sungorus 豆豆', page: 'https://commons.wikimedia.org/wiki/File:Phodopus_sungorus_%E8%B1%86%E8%B1%86.JPG', by: '劉久弘', licence: 'CC BY-SA 3.0', licenceUrl: 'https://creativecommons.org/licenses/by-sa/3.0/' },
  roborovski: { title: 'Roborowski Zwerghamster 001', page: 'https://commons.wikimedia.org/wiki/File:Roborowski_Zwerghamster_001.JPG', by: 'Andreas Fink', licence: 'CC BY-SA 2.5', licenceUrl: 'https://creativecommons.org/licenses/by-sa/2.5/' },
  chinese: { title: 'Brown Chinese Hamster', page: 'https://commons.wikimedia.org/wiki/File:Brown_Chinese_Hamster.jpg', by: 'Ultrasleeper2', licence: 'CC BY-SA 3.0', licenceUrl: 'https://creativecommons.org/licenses/by-sa/3.0/' },
}
