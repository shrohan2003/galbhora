import { Link } from 'react-router'
import { PORTFOLIO, PORTFOLIO_CONTACT } from '../data/site'
import { asset } from '../lib/asset'

export const Contact = () => (
  <div className="contact narrow">
    <img className="contact__her" src={asset('/art/hamsters/campbell-sit-0-520.avif')} width={520} height={503} alt="A Campbell’s dwarf hamster holding a sunflower seed" />
    <h1>Say hello</h1>
    <p>There is no counter and no telephone under the ground. Galbhora is a concept shop, made to show what a small shop on the web can be.</p>
    <p>If you want to talk about it, or have one made for your own company, write to the person who drew and built it: Shanjidul Hasan Rohan, a developer in Dhaka.</p>
    <p className="contact__ways">
      <a className="button" href={PORTFOLIO_CONTACT} target="_blank" rel="noopener">Write to Rohan</a>
      <a className="button button--plain" href={PORTFOLIO} target="_blank" rel="noopener">See other projects</a>
    </p>
    <h2>Is your hamster ill?</h2>
    <p>Then please do not write to anybody here. Call a vet today. Small animals hide it for a long time, and when you can see it, it is urgent. Put her in a <Link to="/products/palki">hard carrier</Link> with some of her own bedding.</p>
  </div>
)
