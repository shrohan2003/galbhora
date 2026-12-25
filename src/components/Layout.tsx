import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigationType } from 'react-router'
import { PORTFOLIO } from '../data/site'
import { asset } from '../lib/asset'
import { useSky } from '../lib/clock'
import { useSpecies } from '../lib/hamster'
import { useHydrated } from '../lib/persisted'
import { pageMeta } from '../meta'
import { BagFace } from './BagFace'
import { ChooserDialog } from './ChooserDialog'
import { Icon } from './Icon'
import { ModeButton } from './ModeButton'

export function Layout() {
  const { pathname, hash } = useLocation()
  const navigation = useNavigationType()
  const main = useRef<HTMLElement>(null)
  const first = useRef(true)
  const [asking, setAsking] = useState(false)
  const species = useSpecies()
  useSky()
  const hydrated = useHydrated()
  // From now on React shows what is really there, see index.html.
  useEffect(() => { if (hydrated) delete document.documentElement.dataset.wait }, [hydrated])

  useEffect(() => {
    document.title = pageMeta(pathname).title
    if (first.current) {
      first.current = false
      return
    }
    // Back and forward keep the browser's own scroll position.
    if (navigation !== 'POP') window.scrollTo(0, 0)
    // Only a new page moves the focus. A filter changes the address too, but must leave the visitor where they are.
    if (!hash) main.current?.focus({ preventScroll: true })
  }, [pathname])

  return (
    <>
      <a className="skip" href="#main">Skip to content</a>
      <header className="sky">
        <div className="sky__air" aria-hidden="true">
          <i className="sky__stars" />
          <img className="sky__cloud sky__cloud--1" src={asset('/art/scene/cloud-1.avif')} width={320} height={165} alt="" loading="lazy" />
          <img className="sky__cloud sky__cloud--2" src={asset('/art/scene/cloud-2.avif')} width={320} height={165} alt="" loading="lazy" />
          <span className="sky__orbit">
            <img className="sky__moon" src={asset('/art/scene/moon.avif')} width={192} height={192} alt="" />
            <img className="sky__sun" src={asset('/art/scene/sun.avif')} width={192} height={192} alt="" loading="lazy" />
          </span>
        </div>
        <div className="sky__row">
          <Link to="/" className="logo">
            <span className="logo__name">Galbhora</span>
            <span className="logo__what">the hamster shop<i> underground</i></span>
          </Link>
          <nav className="sky__nav" aria-label="Main">
            <NavLink to="/shop">Shop</NavLink>
            <NavLink to="/home-builder">Build a home</NavLink>
            <NavLink to="/food">Food</NavLink>
            <NavLink to="/hamsters">Hamsters</NavLink>
          </nav>
          <Link to="/wishlist" className="sky__saved" aria-label="Saved things"><Icon name="heart" size={24} /></Link>
          <ModeButton />
        </div>
        <i className="sky__grass" aria-hidden="true" />
        <button type="button" className="sky__hamster" onClick={() => setAsking(true)} aria-label={species ? `${species.name} lives with you. Change` : 'Who lives with you?'}>
          <i aria-hidden="true" />
          <span aria-hidden="true">{species?.name}</span>
        </button>
        <BagFace className="bagface--sky" />
      </header>

      <main id="main" ref={main} tabIndex={-1}><Outlet /></main>

      <footer className="footer">
        <div className="stripe" aria-hidden="true" />
        <div className="footer__in wrap">
          <p className="footer__name" lang="bn">গালভরা</p>
          <nav aria-label="More">
            <Link to="/hamsters">The five hamsters</Link>
            <Link to="/before-you-get-one">Before you get one</Link>
            <Link to="/food">How much food</Link>
            <Link to="/home-builder">Build a home</Link>
            <Link to="/about">About and sources</Link>
            <Link to="/contact">Contact</Link>
          </nav>
          <p className="footer__line"><a href={PORTFOLIO} target="_blank" rel="noopener">Demo store, designed and built by Shanjidul Hasan Rohan</a></p>
        </div>
      </footer>

      <nav className="bar" aria-label="Shop">
        <NavLink to="/" end><Icon name="burrow" size={25} />Burrow</NavLink>
        <NavLink to="/shop"><Icon name="sack" size={25} />Shop</NavLink>
        <BagFace />
        <NavLink to="/home-builder"><Icon name="hammer" size={25} />Build</NavLink>
        <NavLink to="/wishlist"><Icon name="heart" size={25} />Saved</NavLink>
      </nav>
      <ChooserDialog open={asking} onClose={() => setAsking(false)} />
    </>
  )
}
