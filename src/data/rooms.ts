export const ROOM_IDS = ['home', 'run', 'sleep', 'dig', 'eat', 'chew', 'care'] as const
export type RoomId = (typeof ROOM_IDS)[number]

export interface Room {
  id: RoomId
  /** The word on the sign. */
  name: string
  /** What you find there: "4 homes". */
  things: string
  one: string
}

export const ROOMS: Record<RoomId, Room> = {
  home: { id: 'home', name: 'Home', things: 'homes', one: 'A home starts at 100 x 50 cm of floor. Most cages sold for hamsters are smaller.' },
  run: { id: 'run', name: 'Run', things: 'wheels', one: 'Solid floor, no spokes, and large enough that her back stays straight.' },
  sleep: { id: 'sleep', name: 'Sleep', things: 'nests and hides', one: 'Dark, dry and closed on most sides, like a room under the ground.' },
  dig: { id: 'dig', name: 'Dig', things: 'for digging', one: 'Deep bedding is not a luxury. Digging is what she was made for.' },
  eat: { id: 'eat', name: 'Eat', things: 'for eating', one: 'A good dry mix, a little fresh food, clean water every day.' },
  chew: { id: 'chew', name: 'Chew', things: 'to chew', one: 'Her front teeth never stop growing. Wood and bark keep them short.' },
  care: { id: 'care', name: 'Care', things: 'for care', one: 'The dull things that you are glad to have on the one day you need them.' },
}
export const roomList = ROOM_IDS.map((id) => ROOMS[id])
export const isRoom = (value: unknown): value is RoomId => ROOM_IDS.includes(value as RoomId)
