# Galbhora

A demo hamster shop under the ground. *Galbhora* (গালভরা) is Bangla for "with full cheeks". You say who lives with you, and the whole shop checks itself for her size.

**Live:** https://shrohan2003.github.io/galbhora/

![The burrow at night](docs/home.jpg)

| Build a home | A wheel and a ruler | Phone |
| --- | --- | --- |
| ![Home builder](docs/builder.jpg) | ![Product page](docs/product.jpg) | ![Phone](docs/phone.jpg) |

Galbhora is a concept project and an invented brand, not a real shop. It sells no animals. Checkout works from start to finish, but the last button shows a message instead of placing an order. Nothing typed into the form is sent or stored.

## What it does

- **The shop is a burrow.** Every room is a part of the shop: Home, Run, Sleep, Dig, Eat, Chew, Care. On a phone you go down from room to room, on a laptop you see all of it at once.
- **A hamster lives there by the clock.** In the evening and at night she is awake and runs in the wheel. At noon she sleeps under a sign that asks you to shop quietly.
- **Your hamster decides.** Syrian, Campbell's, Winter White, Roborovski or Chinese: every product says "right for her", or says what is wrong and in how many centimetres.
- **Everything is drawn to scale.** Each product page shows the product next to your hamster with a ruler in front of both.
- **Build a home.** A cage cut open from the side. Choose the depth of the bedding, the wheel and the hide, and see whether the wheel still turns under the lid, how many litres you need and what is missing. The link can be shared, and the hamster moves in when everything is right.
- **The bag is a face.** Her cheeks fill in six steps.
- **An honest page** for people who do not have a hamster yet, with the cost of the first month added up from real products.
- 41 products, search, filters, sorting, a saved list and a bag that stay in the browser. Night first, day mode one press away: the moon sets and the sun comes up.

## Main decisions

**The pictures are programs.** The products are invented, so there is nothing to photograph, and a shop that judges by size needs pictures that are exact. Hamsters, rooms and products are drawn by the Python programs in `art/`, with curves in real centimetres, and saved as AVIF. That is why a 30 cm wheel is always as large next to a Syrian as it should be. Each product is saved in five widths, and since the page knows how wide it draws a thing, the browser never loads more than it shows.

**One file for painter and page.** `src/data/burrow.json` says how large each room is, where its lamp hangs and where things stand. The painter reads it, and the page reads it, so a sign or a wheel cannot end up in the wrong place.

**Rules are small functions with sources.** `src/lib/fit.ts` compares a product with a species. The numbers come from Wood Green, PDSA, RSPCA and others, and the page "About" names them. Where sources disagree, the shop takes the stricter answer.

**The builder is arithmetic, the drawing follows.** `src/lib/plan.ts` knows nothing about pictures. It answers how high the bedding may be on the wheel side, how many litres that is and what is missing. `Cage.tsx` only puts drawings where the numbers say.

**Nothing jumps after loading.** Every page is prerendered. A small script in `index.html` reads the clock, the mode, the hamster and the bag before the first paint, and CSS picks the right picture from there. What the finished page shows for another hamster than yours stays hidden until it is right.

## Structure

```
art             the painting programs (Python, only needed to change a picture)
src/data        products, species, rooms, sources, sizes of the drawings
src/lib         fit rules, home plan, bag, food, clock, scale, filters
src/components  shared parts: rooms, wheel with a runner, cage, ruler, dialogs
src/pages       one file per page
src/test        rules, plan, scale, bag, checkout and page tests
scripts         prerendering, and the fonts cut down to what is used
```

## Run it

Needs Node 22 or newer.

```bash
npm install
npm run dev        # development
npm test           # tests
npm run build      # production build in dist/
npm run preview    # view the build
```

## Credits

The five real photos are listed with their sources in [PHOTOS.md](PHOTOS.md). Typefaces: [Sour Gummy](https://fonts.google.com/specimen/Sour+Gummy), [Atkinson Hyperlegible Next](https://www.brailleinstitute.org/freefont/) and [Atma](https://fonts.google.com/specimen/Atma), all under the SIL Open Font License.

Designed and built by [Shanjidul Hasan Rohan](https://shanjidul-rohan.netlify.app/). Code under the MIT licence.
