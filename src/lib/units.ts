/** Keeps words together that belong on one line: a number and its unit (100 x 50 cm, 3 kg), and "a" with the word after it. */
export const keep = (text: string) =>
  text
    .replace(/(\d) x (?=\d)/g, '$1\u00a0x\u00a0')
    .replace(/(\d) (?=(?:cm|mm|ml|kg|g|litres)\b)/g, '$1\u00a0')
    .replace(/\b([Aa]) (?=[a-z])/g, '$1\u00a0')
