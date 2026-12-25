import { act, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { App } from '../App'
import { render as finishedPage } from '../entry-server'
import { bag, saved } from '../lib/bag'
import { hamster } from '../lib/hamster'
import { setMode } from '../lib/mode'

const open = (path: string) =>
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  )
const main = () => within(screen.getByRole('main'))

beforeEach(() => {
  act(() => {
    bag.set([])
    saved.set([])
    hamster.set(null)
    setMode('night')
  })
  localStorage.clear()
})

describe('night and day', () => {
  it('starts at night and remembers day mode', async () => {
    open('/')
    expect(document.documentElement.dataset.mode).toBe('night')
    expect(localStorage.getItem('galbhora-mode')).toBeNull()
    await userEvent.click(screen.getByRole('button', { name: 'Switch to day mode' }))
    expect(document.documentElement.dataset.mode).toBe('day')
    expect(localStorage.getItem('galbhora-mode')).toBe('day')
    expect(screen.getByRole('button', { name: 'Switch to night mode' })).toBeInTheDocument()
  })
})

describe('the hamster in the front room', () => {
  afterEach(() => vi.useRealTimers())

  it('sleeps at noon, says so, and wakes for a moment when you press her', () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date(2026, 11, 25, 12, 0))
    open('/')
    expect(document.documentElement.dataset.awake).toBe('no')
    expect(screen.getByText('Asleep until about 19:00. You can still shop, quietly.')).toBeInTheDocument()
    act(() => screen.getByRole('button', { name: /asleep. Wake her/ }).click())
    expect(screen.getByText('You woke her. She will remember this.')).toBeInTheDocument()
    act(() => vi.advanceTimersByTime(4100))
    expect(screen.queryByText('You woke her. She will remember this.')).toBeNull()
  })
  it('is awake at 23:00', () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date(2026, 11, 25, 23, 0))
    open('/')
    expect(document.documentElement.dataset.awake).toBe('yes')
    expect(screen.getByRole('button', { name: /with a sunflower seed/ })).toBeInTheDocument()
  })
})

describe('who lives with you', () => {
  it('checks the shop for the chosen hamster and remembers her', async () => {
    open('/')
    await userEvent.click(screen.getByRole('radio', { name: 'Syrian' }))
    expect(JSON.parse(localStorage.getItem('galbhora.hamster')!)).toBe('syrian')
    expect(document.documentElement.dataset.hamster).toBe('syrian')
    expect(screen.getByText(/things are right for a Syrian/)).toBeInTheDocument()
    const wheel = screen.getByRole('link', { name: /Chakka 20/ })
    expect(within(wheel).getByText('Too small')).toBeInTheDocument()
  })
  it('sends "nobody yet" to the honest page', async () => {
    open('/')
    await userEvent.click(screen.getByRole('radio', { name: 'Nobody yet' }))
    expect(screen.getAllByRole('link', { name: /What a hamster needs|Read this before you get one/ })[0]).toHaveAttribute('href', '/before-you-get-one')
  })
})

describe('the shop', () => {
  it('searches, filters by what fits, and can be emptied again', async () => {
    act(() => hamster.set('syrian'))
    open('/shop')
    await userEvent.type(screen.getByRole('searchbox'), 'wheel')
    const before = main().getAllByRole('article').length
    await userEvent.click(screen.getByRole('checkbox', { name: 'Only what fits her' }))
    const after = main().getAllByRole('article').length
    expect(after).toBeLessThan(before)
    expect(main().queryByRole('heading', { name: 'Chakka 20' })).toBeNull()
    await userEvent.type(screen.getByRole('searchbox'), ' elephant')
    expect(screen.getByRole('heading', { name: 'Nothing in this corner.' })).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Show everything' }))
    expect(main().getAllByRole('article').length).toBeGreaterThanOrEqual(28)
  })
  it('saves a thing and shows it on the list', async () => {
    const page = open('/shop?q=coconut')
    await userEvent.click(await screen.findByRole('button', { name: 'Save Narkel' }))
    page.unmount()
    open('/wishlist')
    expect(main().getByRole('heading', { name: 'Narkel' })).toBeInTheDocument()
  })
})

describe('a product', () => {
  afterEach(() => vi.useRealTimers())

  it('shows her in the wheel at night and next to it by day, and only somebody who may use it', () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date(2026, 11, 25, 23, 0))
    const night = open('/products/chakka-20')
    expect(screen.getByRole('img', { name: 'Chakka 20 with a Campbell’s hamster running in it' })).toBeInTheDocument()
    expect(screen.queryByRole('img', { name: /at the same scale/ })).toBeNull()
    night.unmount()
    vi.setSystemTime(new Date(2026, 11, 25, 12, 0))
    open('/products/chakka-20')
    expect(screen.getByRole('img', { name: 'Campbell’s hamster at the same scale' })).toBeInTheDocument()
    expect(screen.queryByRole('img', { name: /running/ })).toBeNull()
  })
  it('has both scenes in the finished page, which does not know the hour', () => {
    const { html } = finishedPage('/products/chakka-30')
    expect(html).toContain('Chakka 30 with a Syrian hamster running in it')
    expect(html).toContain('Syrian hamster at the same scale')
    expect(finishedPage('/products/uthan').html).not.toContain('running in it')
  })
  it('warns about a wheel that is too small', () => {
    act(() => hamster.set('syrian'))
    open('/products/chakka-20')
    expect(screen.getByText(/Too small for a Syrian: she needs at least 30 cm/)).toBeInTheDocument()
  })
  it('picks the version that is right for her', () => {
    act(() => hamster.set('campbell'))
    open('/products/boro-bhoj')
    expect(main().getByText(/Not for a Campbell’s dwarf/)).toBeInTheDocument()
  })
  it('goes into the bag, never more than there are, and her cheeks fill', async () => {
    open('/products/dalan')
    const more = screen.getByRole('button', { name: 'One Dalan more' })
    await userEvent.click(more)
    expect(more).toBeDisabled()
    await userEvent.click(screen.getByRole('button', { name: 'Add to bag' }))
    expect(document.documentElement.dataset.cheeks).toBe('2')
    expect(screen.getAllByRole('link', { name: 'Bag, 2 things' }).length).toBeGreaterThan(0)
    expect(screen.getByRole('button', { name: 'All of them are in your bag' })).toBeDisabled()
  })
  it('offers another one when it is sold out', () => {
    open('/products/gola')
    expect(screen.getByRole('button', { name: 'Sold out for now' })).toBeDisabled()
    expect(main().getByText(/Until it is back/)).toBeInTheDocument()
  })
})

describe('the checkout', () => {
  it('shows mistakes, then only the template message, and keeps nothing', async () => {
    act(() => bag.set([{ slug: 'kaun', quantity: 1 }]))
    open('/checkout')
    await userEvent.click(screen.getByRole('button', { name: 'Place the order' }))
    expect(screen.getByLabelText('Name')).toHaveFocus()
    expect(screen.getByText('Enter an 11-digit mobile number that starts with 01.')).toBeInTheDocument()

    await userEvent.type(screen.getByLabelText('Name'), 'Test Person')
    await userEvent.type(screen.getByLabelText('Mobile number'), '01712345678')
    await userEvent.type(screen.getByLabelText('House, road and area'), 'House 1, Road 4')
    await userEvent.type(screen.getByLabelText('City or district'), 'Dhaka')
    await userEvent.click(screen.getByRole('button', { name: 'Place the order' }))

    expect(screen.getByRole('heading', { name: 'This is just a template. You can have one made for your company.' })).toBeInTheDocument()
    const own = screen.getByRole('link', { name: 'Ask for one of your own' })
    expect(own).toHaveAttribute('href', 'https://shanjidul-rohan.netlify.app/#contact')
    expect(own).toHaveAttribute('target', '_blank')
    expect(JSON.stringify({ ...localStorage })).not.toContain('Test Person')
    await userEvent.click(screen.getByRole('button', { name: 'Go on browsing' }))
    expect(screen.getByRole('heading', { level: 1, name: 'Everything in the burrow' })).toBeInTheDocument()
  })
  it('has nothing to do when the bag is empty', () => {
    open('/checkout')
    expect(screen.getByRole('heading', { name: 'Nothing to send yet.' })).toBeInTheDocument()
  })
})

describe('the home builder', () => {
  it('finds what is missing, puts it right, and puts all of it into the bag', async () => {
    act(() => hamster.set('syrian'))
    open('/home-builder')
    expect(screen.getByRole('heading', { name: 'Still to put right' })).toBeInTheDocument()
    expect(screen.getByText(/The wheel is 20 cm. She needs 30 cm/)).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Put it right for me' }))
    expect(screen.getByRole('heading', { name: 'Right for a Syrian' })).toBeInTheDocument()
    expect(screen.getByRole('radio', { name: /Chakka 30/ })).toBeChecked()
    await userEvent.click(screen.getByRole('button', { name: 'All of it into the bag' }))
    expect(bag.get().map((line) => line.slug)).toEqual(expect.arrayContaining(['uthan', 'kagoj-60', 'chakka-30', 'panch-kamra', 'bali-snan', 'bali', 'fota']))
    expect(Number(document.documentElement.dataset.cheeks)).toBeGreaterThanOrEqual(4)
  })
  it('says what is missing as soon as something is taken out', async () => {
    act(() => hamster.set('syrian'))
    open('/home-builder')
    await userEvent.click(screen.getByRole('button', { name: 'Put it right for me' }))
    await userEvent.click(within(screen.getByRole('group', { name: 'Water' })).getByRole('radio', { name: 'None' }))
    expect(screen.getByRole('heading', { name: 'Still to put right' })).toBeInTheDocument()
    expect(screen.getByText('No water.')).toBeInTheDocument()
  })
  it('opens a shared home', async () => {
    open('/home-builder?for=roborovski&home=dalan&bedding=mishal&cm=30&wheel=chakka-20&hide=narkel&sand=1&water=pukur&tunnel=chhal')
    await waitFor(() => expect(screen.getByRole('radio', { name: /Dalan/ })).toBeChecked())
    expect(screen.getByRole('radio', { name: 'Roborovski' })).toBeChecked()
    expect(screen.getByRole('slider')).toHaveValue('30')
  })
})

describe('food and hamsters', () => {
  it('counts the days of a sack for the chosen hamster', async () => {
    open('/food')
    expect(screen.getByText('100 days')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('radio', { name: 'Winter White' }))
    expect(screen.getByText('125 to 200 days')).toBeInTheDocument()
    expect(hamster.get()).toBe('winter-white')
  })
  it('puts all five on the shelf, each with a link to her own part', () => {
    open('/hamsters')
    for (const name of ['Syrian', 'Chinese', 'Campbell’s', 'Winter White', 'Roborovski']) {
      const place = screen.getByRole('link', { name })
      expect(document.getElementById(place.getAttribute('href')!.slice(1))).toBeInTheDocument()
    }
  })
})

describe('the way out', () => {
  it('opens every other site in a new tab', () => {
    open('/about')
    const out = screen.getAllByRole('link').filter((link) => link.getAttribute('href')?.startsWith('http'))
    expect(out.length).toBeGreaterThan(10)
    for (const link of out) {
      expect(link).toHaveAttribute('target', '_blank')
      expect(link).toHaveAttribute('rel', 'noopener')
    }
    expect(screen.getByRole('link', { name: 'Demo store, designed and built by Shanjidul Hasan Rohan' })).toHaveAttribute('href', 'https://shanjidul-rohan.netlify.app/')
  })
  it('has a page for wrong addresses', () => {
    open('/products/elephant')
    expect(screen.getByRole('heading', { name: 'This tunnel goes nowhere.' })).toBeInTheDocument()
  })
})
