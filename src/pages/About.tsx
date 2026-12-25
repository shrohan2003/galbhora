import { Link } from 'react-router'
import { PHOTOS } from '../data/photos'
import { SOURCES } from '../data/sources'
import { FLOOR, speciesList } from '../data/species'
import { asset } from '../lib/asset'
import { keep } from '../lib/units'

export const About = () => (
  <div className="about wrap">
    <header className="about__head">
      <h1>A shop that looks like her home</h1>
      <p><b lang="bn">গালভরা</b>, galbhora, means “with full cheeks”. This is a concept shop. You can walk through all of it, up to the last button of the checkout, but nothing here can be bought and no hamster is for sale. The products are invented, and their prices are examples.</p>
      <img src={asset('/art/hamsters/syrian-sit-2-520.avif')} width={520} height={503} alt="A Syrian hamster with full cheeks" />
    </header>

    <div className="about__text">
      <div>
        <section>
          <h2>Why it checks everything</h2>
          <p>Most cages and wheels that are sold for hamsters are too small, and the box does not say so. Here you tell the shop who lives with you, and every product answers for itself: right, right with a condition, or wrong, and why.</p>
          <table className="about__rules">
            <caption>The rules behind the marks</caption>
            <thead><tr><th scope="col">Hamster</th><th scope="col">Floor</th><th scope="col">Height</th><th scope="col">Wheel</th><th scope="col">Bars</th><th scope="col">Door</th></tr></thead>
            <tbody>
              {speciesList.map((s) => (
                <tr key={s.id}><th scope="row">{s.name}</th><td>{FLOOR.w} x {FLOOR.d}</td><td>{s.height}</td><td>{s.wheel}</td><td>{s.bars}</td><td>{s.door}</td></tr>
              ))}
            </tbody>
          </table>
          <p className="small">All in centimetres. Floor, height, wheel and door are the least, the gap between bars is the most.</p>
        </section>

        <section>
          <h2>How the pictures were made</h2>
          <p>Every hamster, room and product was drawn for this site with a small painting program, in real centimetres. That is why a wheel is as large next to her as it would be in your room, and why the ruler on each product page is right.</p>
          <p>The names are Bangla words, and most of them say what the thing is. The striped edge is a sunflower seed.</p>
        </section>

        <section id="photos">
          <h2>Photos</h2>
          <p>The five real hamsters on <Link to="/hamsters">their page</Link> are from Wikimedia Commons. We cropped the photos and corrected light and colour a little. Changed versions are shared under the same licence.</p>
          <ul className="about__photos">
            {speciesList.map(({ id, name }) => (
              <li key={id}>{name}: <a href={PHOTOS[id].page} target="_blank" rel="noopener">{PHOTOS[id].title}</a> by <span>{PHOTOS[id].by}</span>, <a href={PHOTOS[id].licenceUrl} target="_blank" rel="noopener">{PHOTOS[id].licence}</a></li>
            ))}
          </ul>
        </section>
      </div>
      <section>
        <h2>Where the facts come from</h2>
        <ul className="about__sources">
          {SOURCES.map((source) => (
            <li key={source.url}><a href={source.url} target="_blank" rel="noopener">{source.title}</a>, {source.who}. <span>{keep(source.for)}</span></li>
          ))}
        </ul>
        <p>Where they disagree, this shop takes the stricter answer. Two examples: some let dwarfs live in pairs, and we say alone. Some allow grapes or a little tomato, and we leave both out.</p>
        <p>One rule has no official source: how wide a door must be. Keepers count on 7&nbsp;cm for a Syrian and 5&nbsp;cm for the small ones, so that she gets through with full cheeks. We do the same.</p>
        <p>This is a shop, not a clinic. If something is wrong with her, ask a vet.</p>
      </section>
    </div>
  </div>
)
