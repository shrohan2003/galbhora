import { useRef, useState, type FormEvent, type HTMLInputAutoCompleteAttribute } from 'react'
import { Link } from 'react-router'
import { BigFace } from '../components/BigFace'
import { TemplateMessage } from '../components/TemplateMessage'
import { Totals } from '../components/Totals'
import { nameOf } from '../data/products'
import { bag, cheekStep, fill, pieces } from '../lib/bag'
import { taka } from '../lib/money'
import { validate, type CheckoutForm, type Errors } from '../lib/validate'

const EMPTY: CheckoutForm = { name: '', phone: '', email: '', address: '', area: '' }

interface Field {
  id: keyof CheckoutForm
  label: string
  hint?: string
  type?: string
  mode?: 'tel' | 'email'
  auto: HTMLInputAutoCompleteAttribute
}
const FIELDS: Field[] = [
  { id: 'name', label: 'Name', auto: 'name' },
  { id: 'phone', label: 'Mobile number', hint: 'The driver calls when he is ten minutes away.', type: 'tel', mode: 'tel', auto: 'tel' },
  { id: 'email', label: 'Email, if you want a receipt', type: 'email', mode: 'email', auto: 'email' },
  { id: 'address', label: 'House, road and area', auto: 'street-address' },
  { id: 'area', label: 'City or district', auto: 'address-level2' },
]

export function Checkout() {
  const lines = bag.use()
  // Lives in memory only. It is never written to the browser's storage and never sent.
  const [form, setForm] = useState(EMPTY)
  const [errors, setErrors] = useState<Errors>({})
  const [done, setDone] = useState(false)
  const element = useRef<HTMLFormElement>(null)
  const count = pieces(lines)

  if (count === 0) {
    return (
      <div className="empty empty--bag">
        <BigFace step={0} count={0} />
        <h1>Nothing to send yet.</h1>
        <p>Her cheeks are empty. Put something in first.</p>
        <p className="empty__ways"><Link to="/shop" className="button">Fill them</Link></p>
      </div>
    )
  }

  const change = (id: keyof CheckoutForm, value: string) => {
    const next = { ...form, [id]: value }
    setForm(next)
    // Once a mistake is shown, it goes away as soon as it is corrected.
    if (errors[id]) setErrors({ ...errors, [id]: validate(next)[id] })
  }

  const send = (event: FormEvent) => {
    event.preventDefault()
    const found = validate(form)
    setErrors(found)
    const first = FIELDS.find(({ id }) => found[id])
    if (first) element.current?.querySelector<HTMLInputElement>(`#${first.id}`)?.focus()
    else setDone(true)
  }

  return (
    <div className="checkout wrap">
      <header>
        <h1>Where shall we bring it?</h1>
        <p>This shop is a demo. You can fill in everything, and nothing is saved or sent.</p>
      </header>
      <form className="panel form" ref={element} onSubmit={send} noValidate>
        {Object.values(errors).some(Boolean) && <p className="form__wrong" role="alert">Something is missing. Look at the marked fields.</p>}
        {FIELDS.map(({ id, label, hint, type = 'text', mode, auto }) => (
          <div key={id} className={`field ${errors[id] ? 'field--wrong' : ''}`}>
            <label htmlFor={id}>{label}</label>
            {hint && <p id={`${id}-hint`} className="field__hint">{hint}</p>}
            <input id={id} name={id} type={type} inputMode={mode} autoComplete={auto} value={form[id]} onChange={(event) => change(id, event.target.value)} aria-invalid={!!errors[id]} aria-describedby={[hint && `${id}-hint`, errors[id] && `${id}-error`].filter(Boolean).join(' ') || undefined} />
            {errors[id] && <p id={`${id}-error`} className="field__error">{errors[id]}</p>}
          </div>
        ))}
        <fieldset className="pay">
          <legend>How do you pay?</legend>
          <label><input type="radio" name="pay" defaultChecked /><span>Cash when it arrives</span></label>
          <label><input type="radio" name="pay" /><span>Card or phone, at the door</span></label>
        </fieldset>
        <button type="submit" className="button">Place the order</button>
      </form>

      <aside className="checkout__sum" aria-label="Your order">
        <BigFace step={cheekStep(count)} count={count} />
        <ul className="num">
          {fill(lines).map(({ slug, option, product, version, quantity, total }) => (
            <li key={`${slug}-${option ?? ''}`}><span>{quantity} x {product.name}{version.option && `, ${nameOf(version.option)}`}</span> <b>{taka(total)}</b></li>
          ))}
        </ul>
        <Totals />
        <Link to="/bag" className="link">Change the bag</Link>
      </aside>
      <TemplateMessage open={done} onClose={() => setDone(false)} />
    </div>
  )
}
