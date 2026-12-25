import { Link } from 'react-router'
import { RoomArt } from '../components/RoomArt'

export const NotFound = () => (
  <div className="lost">
    <div className="lost__room"><RoomArt name="nowhere" first sizes="(min-width: 700px) 640px, 100vw" /></div>
    <div className="lost__text">
      <h1>This tunnel goes nowhere.</h1>
      <p>She started digging here, met a stone, and changed her mind. The page you are looking for is not in the burrow.</p>
      <p className="lost__ways"><Link to="/" className="button">Back to the burrow</Link> <Link to="/shop" className="button button--plain">See all things</Link></p>
    </div>
  </div>
)
