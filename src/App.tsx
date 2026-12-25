import { Route, Routes } from 'react-router'
import { Layout } from './components/Layout'
import { About } from './pages/About'
import { Bag } from './pages/Bag'
import { Before } from './pages/Before'
import { Checkout } from './pages/Checkout'
import { Contact } from './pages/Contact'
import { Food } from './pages/Food'
import { Hamsters } from './pages/Hamsters'
import { Home } from './pages/Home'
import { HomeBuilder } from './pages/HomeBuilder'
import { NotFound } from './pages/NotFound'
import { Product } from './pages/Product'
import { Shop } from './pages/Shop'
import { Wishlist } from './pages/Wishlist'

export const App = () => (
  <Routes>
    <Route element={<Layout />}>
      <Route index element={<Home />} />
      <Route path="shop" element={<Shop />} />
      <Route path="products/:slug" element={<Product />} />
      <Route path="home-builder" element={<HomeBuilder />} />
      <Route path="food" element={<Food />} />
      <Route path="hamsters" element={<Hamsters />} />
      <Route path="before-you-get-one" element={<Before />} />
      <Route path="wishlist" element={<Wishlist />} />
      <Route path="bag" element={<Bag />} />
      <Route path="checkout" element={<Checkout />} />
      <Route path="about" element={<About />} />
      <Route path="contact" element={<Contact />} />
      <Route path="*" element={<NotFound />} />
    </Route>
  </Routes>
)
