import { products } from './data/products'

const pages: Record<string, [title: string, description: string]> = {
  '/': ['Galbhora, the hamster shop underground', 'Say who lives with you, and the whole shop checks itself: homes, wheels, bedding and food that really fit your hamster. A concept store.'],
  '/shop': ['Everything in the burrow | Galbhora', '41 things for five kinds of hamster, each drawn to scale next to her, each with a clear answer: right for her, or not, and why.'],
  '/home-builder': ['Build a home for your hamster, to scale | Galbhora', 'Choose cage, bedding, wheel and hide, and see in centimetres whether the wheel still turns, how much bedding you need and what is missing.'],
  '/food': ['How much does a hamster eat? | Galbhora', 'One spoon a day. See how long a sack of seed mix lasts for your hamster, and what she may never eat.'],
  '/hamsters': ['The five hamsters, at the same scale | Galbhora', 'Syrian, Campbell’s, Winter White, Roborovski and Chinese: size, temper, wheel and home, each with a real photo.'],
  '/before-you-get-one': ['Before you get a hamster | Galbhora', 'Two to three years, awake at night, and what the first month really costs. Read this before you get one.'],
  '/wishlist': ['Saved for later | Galbhora', 'The things you saved, kept in this browser.'],
  '/bag': ['Her cheeks | Galbhora', 'What is in your bag, and how full her cheeks are.'],
  '/checkout': ['Checkout | Galbhora', 'A demo checkout. Nothing you type is saved or sent.'],
  '/about': ['About this shop and its sources | Galbhora', 'Why the shop checks every product, where the facts come from, and how the pictures were made.'],
  '/contact': ['Contact | Galbhora', 'Galbhora is a concept shop, designed and built by Shanjidul Hasan Rohan in Dhaka.'],
}

/** Every address of the site, for the prerendered pages. */
export const paths = [...Object.keys(pages), ...products.map((p) => `/products/${p.slug}`), '/404']

export function pageMeta(path: string) {
  const product = products.find((p) => path === `/products/${p.slug}`)
  const [title, description] = product ? [`${product.name}, ${product.what} | Galbhora`, product.text] : (pages[path] ?? ['This tunnel goes nowhere | Galbhora', 'This page does not exist.'])
  return { title, description, image: '/look/share.jpg' }
}
