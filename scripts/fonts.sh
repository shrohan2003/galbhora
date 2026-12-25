#!/bin/bash
# Makes the small font files in public/fonts from the @fontsource packages.
# Needs pyftsubset (pip install fonttools brotli). Run it again when a page uses new characters.
cd "$(dirname "$0")/.." || exit 1
SUB=${PYFTSUBSET:-pyftsubset}
F=node_modules
LATIN='U+0020-007E,U+00A0,U+00B0,U+00B7,U+00D7,U+00E9,U+2018,U+2019,U+201C,U+201D,U+2026,U+2212'
BANGLA=$(cat src/data/*.ts src/pages/*.tsx src/components/*.tsx 2>/dev/null | grep -oP '[\x{0980}-\x{09FF}]' | sort -u | tr -d '\n')
$SUB $F/@fontsource-variable/sour-gummy/files/sour-gummy-latin-standard-normal.woff2 --unicodes="$LATIN" --layout-features='kern,liga,mark,mkmk,tnum' --flavor=woff2 --output-file=public/fonts/sour-gummy.woff2
$SUB $F/@fontsource-variable/atkinson-hyperlegible-next/files/atkinson-hyperlegible-next-latin-wght-normal.woff2 --unicodes="$LATIN" --layout-features='kern,liga,mark,mkmk,tnum' --flavor=woff2 --output-file=public/fonts/atkinson.woff2
# Atma twice: a tiny file with the taka sign and the name of the shop, and one with all Bangla words.
$SUB $F/@fontsource/atma/files/atma-bengali-600-normal.woff2 --text='৳গালভরা' --layout-features='*' --flavor=woff2 --output-file=public/fonts/atma-small.woff2
$SUB $F/@fontsource/atma/files/atma-bengali-600-normal.woff2 --text="$BANGLA" --layout-features='*' --flavor=woff2 --output-file=public/fonts/atma.woff2
ls -l public/fonts
