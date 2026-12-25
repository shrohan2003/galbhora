import { keep } from '../lib/units'
import type { RoomId } from './rooms'

export type Size = [width: number, depth: number, height: number]

export interface OptionValue {
  id: string
  /** Next to the title of the options, for example Doors: 7 cm. */
  label: string
  /** Where that title is missing, for example in the bag: 7 cm doors. */
  alone?: string
  price?: number
  stock?: number
  size?: Size
  /** Wheel diameter or door width of this version, in cm. */
  wheel?: number
  door?: number
  /** Another drawing for this version. */
  art?: string
}

export interface Product {
  slug: string
  name: string
  bn: string
  /** What the Bangla name means. */
  means: string
  room: RoomId
  /** One line: what it is. */
  what: string
  price: number
  stock: number
  /** Outer size in cm. */
  size: Size
  text: string
  facts: [label: string, value: string][]
  options?: { label: string; values: OptionValue[] }
  /** Things that go with it. */
  with: string[]
  // What the fit rules need to know.
  home?: { floor: [width: number, depth: number]; height: number; bars?: number; bedding: number }
  wheel?: number
  door?: number
  food?: 'syrian' | 'dwarf'
  bedding?: { litres: number }
  grams?: number
  /** Said on every page of this product, whoever lives with you. */
  note?: string
  /** Name of the drawing, when it is not the slug. */
  art?: string
}

export const products: Product[] = [
  // ------------------------------------------------------------ home
  {
    slug: 'uthan', name: 'Uthan', bn: 'উঠান', means: 'courtyard', room: 'home', what: 'Pine and glass home, 100 x 50 cm', price: 8900, stock: 6, size: [103, 53, 54],
    text: 'Glass in front, solid pine on three sides, a lid of fine mesh that lifts off. The front is closed up to 30 cm, so the bedding stays inside when she moves the furniture. This is the smallest home we call a home.',
    facts: [['Floor inside', '100 x 50 cm'], ['Height inside', '50 cm'], ['Bedding up to', '30 cm deep'], ['Lid', 'Steel mesh, 6 mm, in a frame'], ['Weight', '14 kg, comes flat']],
    home: { floor: [100, 50], height: 50, bedding: 30 }, with: ['chakka-30', 'kagoj-60', 'panch-kamra'],
    note: 'Shown furnished. Wheel, hide and bedding are sold on their own.',
  },
  {
    slug: 'dalan', name: 'Dalan', bn: 'দালান', means: 'mansion', room: 'home', what: 'Walnut-stained home, 120 x 60 cm', price: 13800, stock: 2, size: [123, 63, 64],
    text: 'Nearly half as much floor again as the Uthan, and ten more centimetres of height: 38 cm of bedding on her digging side, and still room for the largest wheel.',
    facts: [['Floor inside', '120 x 60 cm'], ['Height inside', '60 cm'], ['Bedding up to', '38 cm deep'], ['Lid', 'Steel mesh, 6 mm, in two parts'], ['Weight', '21 kg, comes flat']],
    home: { floor: [120, 60], height: 60, bedding: 38 }, with: ['piri', 'chakka-30', 'kagoj-60'],
    note: 'Shown furnished. Wheel, hide and bedding are sold on their own.',
  },
  {
    slug: 'jali', name: 'Jali', bn: 'জালি', means: 'lattice', room: 'home', what: 'Wire top on a deep tray, 100 x 54 cm', price: 6400, stock: 5, size: [102, 56, 52],
    text: 'Good air in a hot flat, and quick to clean. The price for it: the bedding can only be as deep as the tray. Give her a dig box as well.',
    facts: [['Floor inside', '100 x 54 cm'], ['Height inside', '50 cm'], ['Bedding up to', '15 cm deep'], ['Gap between bars', '9.5 mm'], ['Weight', '7 kg']],
    home: { floor: [100, 54], height: 50, bars: 0.95, bedding: 15 }, with: ['khoni', 'chakka-30', 'kagoj-30'],
    note: 'Shown furnished. Wheel, hide and bedding are sold on their own.',
  },
  {
    slug: 'kutir', name: 'Kutir', bn: 'কুটির', means: 'hut', room: 'home', what: 'Glass sick bay, 80 x 40 cm', price: 4500, stock: 4, size: [80, 40, 40],
    text: 'This tank is too small to live in, and we keep it for one reason: after an operation, or with a hurt foot, a hamster needs a few days in a small, clean, flat place where you can see her. For everyday life take the Uthan.',
    facts: [['Floor inside', '79 x 39 cm'], ['Height inside', '38 cm'], ['Use', 'For days, not for life'], ['Weight', '9 kg']],
    home: { floor: [79, 39], height: 38, bedding: 25 }, with: ['tula-na', 'pukur', 'nikti'],
    note: 'A hospital cage. Ask your vet how long she should stay in it.',
  },
  // ------------------------------------------------------------ run
  {
    slug: 'chakka-30', name: 'Chakka 30', bn: 'চাক্কা ৩০', means: 'wheel', room: 'run', what: 'Cork-lined birch wheel, 30 cm', price: 2600, stock: 9, size: [30, 14, 33], wheel: 30,
    text: 'A running wheel with a closed back and a track of pressed cork: quiet, warm under the feet, and nothing a foot could get caught in. Two sealed ball bearings carry it.',
    facts: [['Diameter', '30 cm'], ['Track', '11 cm wide, cork on birch'], ['Height with stand', '33 cm'], ['Bearings', 'Two, sealed']], with: ['piri', 'uthan', 'nikti'],
  },
  {
    slug: 'nirob', name: 'Nirob', bn: 'নীরব', means: 'silent', room: 'run', what: 'Silent wheel you can wash', price: 1950, stock: 12, size: [30, 13, 33], wheel: 30, art: 'nirob-30',
    text: 'For everyone whose bed is in the same room. The bearing sits in rubber and the track has low ribs instead of slits. Rinse it with warm water when she has used it as a toilet. She will.',
    facts: [['Track', '10 cm wide, ribbed, no slits'], ['Bearings', 'One, sealed, in rubber'], ['Material', 'Polypropylene'], ['Cleaning', 'Warm water']],
    options: { label: 'Diameter', values: [{ id: '30', label: '30 cm', wheel: 30, size: [30, 13, 33] }, { id: '21', label: '21 cm', wheel: 21, price: 1290, stock: 7, size: [21, 9, 24], art: 'nirob-21' }] }, with: ['piri', 'uthan', 'kagoj-60'],
  },
  {
    slug: 'chakka-28', name: 'Chakka 28', bn: 'চাক্কা ২৮', means: 'wheel', room: 'run', what: 'Walnut-stained wheel, 28 cm', price: 2150, stock: 0, size: [28, 13, 31], wheel: 28,
    text: 'The dark sister of the Chakka 30, with a wooden track. Lovely for the dwarfs. For a Syrian it is two centimetres short, whatever other shops say.',
    facts: [['Diameter', '28 cm'], ['Track', '10 cm wide, solid birch'], ['Height with stand', '31 cm'], ['Bearings', 'Two, sealed']], with: ['piri', 'uthan', 'kagoj-60'],
  },
  {
    slug: 'chakka-20', name: 'Chakka 20', bn: 'চাক্কা ২০', means: 'wheel', room: 'run', what: 'Cork-lined birch wheel, 20 cm', price: 1250, stock: 11, size: [20, 9, 23], wheel: 20,
    text: 'The small wheel for the three dwarfs. It turns so easily that even a Roborovski of twenty grams gets it going.',
    facts: [['Diameter', '20 cm'], ['Track', '7 cm wide, cork on birch'], ['Height with stand', '23 cm'], ['Bearings', 'Two, sealed']], with: ['uthan', 'bali-snan', 'narkel'],
  },
  {
    slug: 'piri', name: 'Piri', bn: 'পিঁড়ি', means: 'low stool', room: 'run', what: 'Platform for the wheel, 15 cm high', price: 850, stock: 8, size: [32, 22, 15],
    text: 'Heavy things sink when she digs under them. Stand the wheel on this low stool, put it on the floor of the home first, and fill the bedding in around it.',
    facts: [['Top', '32 x 22 cm'], ['Height', '15 cm'], ['Carries', '10 kg'], ['Material', 'Birch, water-based varnish']], with: ['chakka-30', 'dalan', 'kagoj-60'],
  },
  // ------------------------------------------------------------ sleep
  {
    slug: 'panch-kamra', name: 'Panch-kamra', bn: 'পাঁচ কামরা', means: 'five rooms', room: 'sleep', what: 'Flat house with five rooms', price: 1650, stock: 7, size: [30, 20, 12], door: 7,
    text: 'In the wild her bedroom and her pantry are separate rooms. This house has the same plan. It has no floor, so it stands on the bedding and she digs on below it. The roof lifts off for you.',
    facts: [['Rooms', 'Five, joined by doors'], ['Floor', 'None, she digs on below'], ['Roof', 'Lifts off'], ['Material', 'Birch, untreated']],
    options: { label: 'Doors', values: [{ id: '7', label: '7 cm', alone: '7 cm doors', door: 7 }, { id: '5', label: '5 cm', alone: '5 cm doors', door: 5, stock: 3 }] }, with: ['tula-na', 'kagoj-60', 'khor'],
  },
  {
    slug: 'matir-ghor', name: 'Matir Ghor', bn: 'মাটির ঘর', means: 'house of clay', room: 'sleep', what: 'Clay cave, cool in summer', price: 780, stock: 10, size: [16, 14, 10], door: 7,
    text: 'Clay feels cool on a warm day. Wet the outside on a hot April night and it gets cooler than the room, like an old water jar. The white pattern is painted the way village walls are painted with rice paste.',
    facts: [['Door', '7 cm'], ['Material', 'Fired clay, no glaze inside'], ['In the heat', 'Wet the outside, not the inside'], ['Weight', '900 g']], with: ['bali-snan', 'pukur', 'tula-na'],
  },
  {
    slug: 'narkel', name: 'Narkel', bn: 'নারকেল', means: 'coconut', room: 'sleep', what: 'Coconut shell with its fibre', price: 320, stock: 14, size: [12, 12, 11], door: 5.5,
    text: 'A whole coconut, scraped clean and dried, with the fibre left on. She pulls the fibre out and builds with it. That is the idea.',
    facts: [['Door', '5.5 cm'], ['Inside', 'About 9 cm across'], ['Material', 'Coconut shell and fibre']], with: ['khor', 'tula-na', 'bakol'],
  },
  {
    slug: 'ghasher-basa', name: 'Ghasher Basa', bn: 'ঘাসের বাসা', means: 'nest of grass', room: 'sleep', what: 'Nest of plaited hay', price: 420, stock: 2, size: [14, 14, 14], door: 5.5,
    text: 'Bed and breakfast. It is plaited from meadow hay without wire or glue, and it gets smaller from the inside.',
    facts: [['Door', '5.5 cm, she makes it wider'], ['Lasts', 'Two weeks to three months'], ['Material', 'Meadow hay, nothing else']], with: ['khor', 'kagoj-30', 'narkel'],
  },
  {
    slug: 'tula-na', name: 'Tula Na', bn: 'তুলা না', means: 'not cotton', room: 'sleep', what: 'Nesting paper, 60 g', price: 180, stock: 25, size: [13, 9, 16],
    text: 'Soft paper tissue without scent, cut in strips. Never give her cotton wool or anything that looks like it. The threads wind around her legs and stick in her cheeks.',
    facts: [['Material', 'Paper tissue, no scent, no dye'], ['Enough for', 'Four nests'], ['Also good', 'Plain toilet paper from your bathroom']], with: ['panch-kamra', 'narkel', 'matir-ghor'],
  },
  {
    slug: 'chhal', name: 'Chhal', bn: 'ছাল', means: 'bark', room: 'sleep', what: 'Cork bark tunnel, 25 cm', price: 690, stock: 5, size: [25, 10, 10], door: 7.5,
    text: 'A tube of cork bark as it came off the tree. Lay it half into the bedding and it becomes the front door of her burrow.',
    facts: [['Inside', 'About 7.5 cm across'], ['Length', '25 cm'], ['Material', 'Cork oak bark, baked clean']], with: ['nol', 'kagoj-60', 'bakol'],
  },
  // ------------------------------------------------------------ dig
  {
    slug: 'kagoj-60', name: 'Kagoj 60', bn: 'কাগজ ৬০', means: 'paper', room: 'dig', what: 'Soft paper bedding, 60 litres', price: 1450, stock: 18, size: [43, 20, 55], bedding: { litres: 60 },
    text: 'Unprinted paper, torn into flakes that hold a tunnel. It soaks up well, makes hardly any dust and smells of nothing. Two sacks fill an Uthan.',
    facts: [['Volume', '60 litres when loosened'], ['Material', 'Unprinted paper'], ['Holds tunnels', 'Very well, when pressed down'], ['Weight', '3.6 kg']], with: ['khor', 'uthan', 'nol'],
  },
  {
    slug: 'kagoj-30', name: 'Kagoj 30', bn: 'কাগজ ৩০', means: 'paper', room: 'dig', what: 'Soft paper bedding, 30 litres', price: 790, stock: 21, size: [32, 15, 40], bedding: { litres: 30 },
    text: 'The same paper in a sack you can carry home on a rickshaw. Right for a change of bedding, or for a dig box.',
    facts: [['Volume', '30 litres when loosened'], ['Material', 'Unprinted paper'], ['Holds tunnels', 'Very well, when pressed down'], ['Weight', '1.8 kg']], with: ['khor', 'khoni', 'jharu'],
  },
  {
    slug: 'shon', name: 'Shon', bn: 'শণ', means: 'hemp', room: 'dig', what: 'Hemp bedding, 30 litres', price: 680, stock: 14, size: [31, 14, 39], bedding: { litres: 30 },
    text: 'The soft core of hemp stalks, chopped short and sieved. It smells of nothing and rots down well. Alone it falls in, so mix it with paper or hay when she likes to dig.',
    facts: [['Volume', '30 litres'], ['Material', 'Hemp core, sieved'], ['Holds tunnels', 'Only when mixed'], ['Weight', '3.1 kg']], with: ['kagoj-60', 'khor', 'nol'],
  },
  {
    slug: 'mishal', name: 'Mishal', bn: 'মিশাল', means: 'mixture', room: 'dig', what: 'Burrow mix, 50 litres', price: 1250, stock: 9, size: [38, 18, 49], bedding: { litres: 50 },
    text: 'Paper, hemp and hay, already mixed. The hay works like the steel in concrete: with it, a tunnel stays a tunnel.',
    facts: [['Volume', '50 litres'], ['Mix', '60% paper, 25% hemp, 15% hay'], ['Holds tunnels', 'Best of all'], ['Weight', '3.9 kg']], with: ['nol', 'dalan', 'chhal'],
  },
  {
    slug: 'kuchi', name: 'Kuchi', bn: 'কুচি', means: 'shreds', room: 'dig', what: 'Aspen flakes, 25 litres', price: 720, stock: 12, size: [29, 13, 36], bedding: { litres: 25 },
    text: 'Dust-extracted aspen, which has none of the strong oils of pine or cedar. Still, it is wood, and wood makes dust. We would take paper and use this for a corner that needs scratching.',
    facts: [['Volume', '25 litres'], ['Material', 'Aspen, dust extracted twice'], ['Holds tunnels', 'Badly'], ['Weight', '2.4 kg']], with: ['kagoj-60', 'khor', 'chhal'],
    note: 'Second choice. Some rescue centres advise against any wood shavings.',
  },
  {
    slug: 'khor', name: 'Khor', bn: 'খড়', means: 'hay', room: 'dig', what: 'Meadow hay, 1 kg', price: 350, stock: 16, size: [30, 18, 17], grams: 1000,
    text: 'Long, green and dry. Layer it through the bedding and the tunnels hold. She also eats it, sleeps in it and carries it around for reasons of her own.',
    facts: [['Weight', '1 kg'], ['Use', 'One handful for each layer of bedding'], ['Keep it', 'Dry and airy, never in plastic']], with: ['kagoj-60', 'shon', 'ghasher-basa'],
  },
  {
    slug: 'bali', name: 'Bali', bn: 'বালি', means: 'sand', room: 'dig', what: 'Bathing sand, 3 kg', price: 420, stock: 13, size: [18, 9, 23], grams: 3000,
    text: 'Sand is her bathroom: she rolls in it and the fur comes out clean. Washed, round grains, dried hot. Sand, never bathing dust. Dust gets into her lungs.',
    facts: [['Weight', '3 kg, three fillings'], ['Grain', '0.2 to 0.5 mm, round'], ['Nothing added', 'No scent, no calcium'], ['Sieve it', 'Every few days']], with: ['bali-snan', 'jharu', 'matir-ghor'],
  },
  {
    slug: 'bali-snan', name: 'Bali Snan', bn: 'বালি স্নান', means: 'sand bath', room: 'dig', what: 'Sand bath, glazed clay, 22 cm', price: 650, stock: 8, size: [22, 16, 7],
    text: 'Really an oven dish: heavy, so she cannot tip it over, and easy to wash. Fill it two centimetres deep and look away. She likes to bathe alone.',
    facts: [['Size', '22 x 16 x 7 cm'], ['Sand for one filling', '1 kg'], ['Material', 'Glazed clay'], ['Weight', '1.2 kg']], with: ['bali', 'jharu', 'matir-ghor'],
  },
  {
    slug: 'khoni', name: 'Khoni', bn: 'খনি', means: 'mine', room: 'dig', what: 'Dig box with coco soil', price: 1150, stock: 5, size: [30, 20, 14],
    text: 'A box of its own for wet work. Pour water on the coco brick, wait an hour, and it becomes six litres of dark, loose soil. Bury a few seeds in it before you go to bed.',
    facts: [['Box', '30 x 20 x 14 cm, pine'], ['Soil', 'One coco brick, makes 6 litres'], ['Keep the soil', 'Damp, not wet'], ['Change it', 'Every two months']], with: ['kaun', 'jali', 'nol'],
  },
  {
    slug: 'nol', name: 'Nol', bn: 'নল', means: 'pipe', room: 'dig', what: 'Three thick card tubes', price: 190, stock: 30, size: [28, 8, 15], door: 7,
    text: 'Ready-made tunnels for the first night, before she has dug her own. When they are chewed through they have done their job.',
    facts: [['Inside', '7 cm across'], ['Length', '28 cm, three pieces'], ['Material', 'Plain card, starch glue']], with: ['mishal', 'chhal', 'panch-kamra'],
  },
  // ------------------------------------------------------------ eat
  {
    slug: 'boro-bhoj', name: 'Boro Bhoj', bn: 'বড় ভোজ', means: 'big feast', room: 'eat', what: 'Seed mix for Syrians, 1 kg', price: 560, stock: 22, size: [17, 8, 25], food: 'syrian', grams: 1000,
    text: 'Oats, wheat, peas, a little maize, pumpkin seeds and striped sunflower seeds. No coloured biscuits, no honey, no dried fruit. Scatter it in the bedding so that she has to look for it.',
    facts: [['Weight', '1 kg, about 100 days'], ['Protein', '17%'], ['Fat', '7%'], ['Added sugar', 'None'], ['Sunflower seeds', '6%']], with: ['bati', 'poka', 'kaun'],
  },
  {
    slug: 'chhoto-bhoj', name: 'Chhoto Bhoj', bn: 'ছোট ভোজ', means: 'small feast', room: 'eat', what: 'Seed mix for dwarfs, 1 kg', price: 590, stock: 17, size: [17, 8, 25], food: 'dwarf', grams: 1000,
    text: 'Small seeds for small hands: millet, linseed, wheat and oats, hardly any maize. Dwarf hamsters get diabetes easily, so this mix has less sugar and starch than the other one.',
    facts: [['Weight', '1 kg, 125 to 200 days'], ['Protein', '18%'], ['Fat', '6%'], ['Added sugar', 'None'], ['Maize', 'Under 2%']], with: ['bati', 'poka', 'kaun'],
  },
  {
    slug: 'poka', name: 'Poka', bn: 'পোকা', means: 'insect', room: 'eat', what: 'Dried mealworms, 100 g', price: 350, stock: 15, size: [10, 10, 12], grams: 100,
    text: 'She is not a vegetarian. One or two at a time, a few evenings a week, straight from your fingers. It is the quickest way to become friends.',
    facts: [['Weight', '100 g'], ['Amount', 'One or two at a time'], ['How often', 'A few times a week'], ['Keep it', 'Dry, lid closed']], with: ['boro-bhoj', 'chhoto-bhoj', 'nikti'],
  },
  {
    slug: 'kaun', name: 'Kaun', bn: 'কাউন', means: 'foxtail millet', room: 'eat', what: 'Five sprays of millet', price: 220, stock: 12, size: [27, 8, 9], grams: 80,
    text: 'Millet on the stalk. Push the stems into the bedding and let her harvest: she bends them down, fills her cheeks and walks off with everything.',
    facts: [['Content', 'Five sprays, about 80 g'], ['Amount', 'A thumb-long piece now and then'], ['Material', 'Foxtail millet, dried']], with: ['khoni', 'chhoto-bhoj', 'mishal'],
  },
  {
    slug: 'bati', name: 'Bati', bn: 'বাটি', means: 'bowl', room: 'eat', what: 'Food bowl, glazed clay, 8.6 cm', price: 240, stock: 20, size: [8.6, 8.6, 4],
    text: 'Heavy enough to stay where it is. If you scatter the food, use it for fresh vegetables. The stripes are borrowed from a sunflower seed.',
    facts: [['Size', '8.6 cm across, 4 cm high'], ['Material', 'Glazed clay'], ['Weight', '210 g']],
    options: { label: 'Colour', values: [{ id: 'yellow', label: 'Sunflower' }, { id: 'pink', label: 'Pink nose', art: 'bati-pink' }, { id: 'leaf', label: 'Leaf', art: 'bati-leaf', stock: 4 }] }, with: ['boro-bhoj', 'pukur', 'chhoto-bhoj'],
  },
  {
    slug: 'fota', name: 'Fota', bn: 'ফোঁটা', means: 'drop', room: 'eat', what: 'Water bottle on a stand, 250 ml', price: 380, stock: 9, size: [12, 9, 23],
    text: 'Glass bottle, steel spout, wooden stand: no suction cup that lets go at three in the morning. Tap the ball every day to see that it still drips.',
    facts: [['Content', '250 ml'], ['Spout', 'Stainless steel, 3 cm above the floor'], ['Change the water', 'Every day']], with: ['pukur', 'bati', 'boro-bhoj'],
  },
  {
    slug: 'pukur', name: 'Pukur', bn: 'পুকুর', means: 'pond', room: 'eat', what: 'Water dish, glazed clay, 8 cm', price: 210, stock: 19, size: [8, 8, 2.6],
    text: 'Many hamsters drink more, and more comfortably, from a dish. Low rim, heavy foot. Put it on a tile, away from her digging side.',
    facts: [['Size', '8 cm across, 2.6 cm high'], ['Content', '60 ml'], ['Material', 'Glazed clay']], with: ['fota', 'bati', 'bali-snan'],
  },
  // ------------------------------------------------------------ chew
  {
    slug: 'apel-dal', name: 'Apel-dal', bn: 'আপেল ডাল', means: 'apple branch', room: 'chew', what: 'Bundle of apple twigs', price: 180, stock: 24, size: [17, 6, 8],
    text: 'Eight twigs from unsprayed trees, bark and all. First she peels them, then she chews them, then she wants new ones.',
    facts: [['Content', 'Eight pieces, 15 cm'], ['Wood', 'Apple, unsprayed, dried'], ['Also good', 'Hazel and willow']], with: ['dhundul', 'bakol', 'gola'],
  },
  {
    slug: 'dhundul', name: 'Dhundul', bn: 'ধুন্দুল', means: 'loofah', room: 'chew', what: 'Three slices of loofah', price: 120, stock: 28, size: [15, 4, 8],
    text: 'The gourd that people wash their backs with, dried and sliced. Soft enough for old teeth, tough enough for one busy evening.',
    facts: [['Content', 'Three slices, 7 cm'], ['Material', 'Loofah, nothing added']], with: ['apel-dal', 'gola', 'bakol'],
  },
  {
    slug: 'gola', name: 'Gola', bn: 'গোলা', means: 'ball', room: 'chew', what: 'Woven willow ball, 8 cm', price: 150, stock: 0, size: [7.5, 7.5, 7.8],
    text: 'Hide a pea in it and watch her work. Woven from peeled willow without wire.',
    facts: [['Size', '8 cm across'], ['Material', 'Willow, no glue, no wire']], with: ['dhundul', 'apel-dal', 'kaun'],
  },
  {
    slug: 'daantal', name: 'Daantal', bn: 'দাঁতাল', means: 'big-toothed', room: 'chew', what: 'Four hard chews, vegetable starch', price: 260, stock: 11, size: [14, 5, 7], grams: 120,
    text: 'Hard, plant-based chews in the shape of a seed. No sugar and no dye: the colours are spinach, beetroot and carrot. One a month is plenty. The rest of the time: wood.',
    facts: [['Content', 'Four pieces, 30 g each'], ['Made of', 'Maize starch, cellulose, vegetables'], ['How often', 'One a month']], with: ['apel-dal', 'dhundul', 'bakol'],
  },
  {
    slug: 'bakol', name: 'Bakol', bn: 'বাকল', means: 'tree bark', room: 'chew', what: 'Cork bark bridge, 21 cm', price: 480, stock: 6, size: [21, 14, 9.5],
    text: 'A half pipe of cork bark. She sits on it, sleeps under it and shortens it from both ends.',
    facts: [['Size', '21 x 14 x 9.5 cm'], ['Material', 'Cork oak bark, baked clean'], ['Room below', '15 cm wide, 6 cm high']], with: ['chhal', 'apel-dal', 'nol'],
  },
  // ------------------------------------------------------------ care
  {
    slug: 'palki', name: 'Palki', bn: 'পালকি', means: 'palanquin', room: 'care', what: 'Hard carrier for the way to the vet', price: 950, stock: 7, size: [29, 19, 23],
    text: 'Solid tray, clear lid, air slots she cannot chew. Put in some bedding from her own nest: it smells of home. A cardboard box is not a carrier. It is a snack.',
    facts: [['Size', '29 x 19 x 23 cm'], ['Closes with', 'Two clips'], ['Put in', 'Used bedding, a hide, a piece of cucumber']], with: ['nikti', 'tula-na', 'kutir'],
  },
  {
    slug: 'nikti', name: 'Nikti', bn: 'নিক্তি', means: 'goldsmith’s balance', room: 'care', what: 'Scale that shows 0.1 g', price: 890, stock: 8, size: [20, 15, 10],
    text: 'Weigh her once a week, at the same hour, and write it down. A hamster hides that she is ill for as long as she can. Her weight cannot.',
    facts: [['Shows', '0.1 g, up to 500 g'], ['Bowl', '16 cm, lifts off'], ['Power', 'Two AAA cells']], with: ['palki', 'poka', 'kutir'],
  },
  {
    slug: 'bera', name: 'Bera', bn: 'বেড়া', means: 'fence', room: 'care', what: 'Folding playpen, 110 cm', price: 1900, stock: 3, size: [110, 110, 38],
    text: 'A room of her own on your floor: eight cloth panels with mesh windows and a bottom that keeps her off the tiles. Stay with her. She plans things.',
    facts: [['Across', '110 cm'], ['Height', '38 cm'], ['Folds to', '30 x 38 cm'], ['Weight', '900 g']], with: ['nol', 'chhal', 'bakol'],
    note: 'Never leave her alone in it. A dry bathtub works too.',
  },
  {
    slug: 'jharu', name: 'Jharu', bn: 'ঝাড়ু', means: 'broom', room: 'care', what: 'Brush, scoop and spray bottle', price: 420, stock: 10, size: [23, 9, 21],
    text: 'Take the wet corner out every day. Change part of the bedding every two or three weeks and always leave some of the old, clean part in, or she feels she has moved house.',
    facts: [['Content', 'Brush, slotted scoop, empty bottle'], ['Fill the bottle with', 'Water and a little white vinegar'], ['Bottle', '300 ml']], with: ['kagoj-30', 'bali', 'bali-snan'],
  },
]

export const bySlug = (slug: string) => products.find((product) => product.slug === slug)
export const inRoom = (room: RoomId) => products.filter((product) => product.room === room)

/** The version of a product the visitor picked, with everything filled in. */
export function versionOf(product: Product, optionId?: string) {
  const value = product.options?.values.find((v) => v.id === optionId) ?? product.options?.values[0]
  return {
    option: value,
    price: value?.price ?? product.price,
    stock: value?.stock ?? product.stock,
    size: value?.size ?? product.size,
    wheel: value?.wheel ?? product.wheel,
    door: value?.door ?? product.door,
    art: value?.art ?? product.art ?? product.slug,
  }
}
export type Version = ReturnType<typeof versionOf>

/** The name of a version where the title of the options is missing: 30 cm, 7 cm doors, Sunflower. */
export const nameOf = (value: OptionValue) => keep(value.alone ?? value.label)
