#!/bin/sh
# Build a deck in the ltx-talk theme to a tagged PDF and validate it as PDF/UA-2.
# Usage, from the deck's folder: UCL_SANS_DIR=<folder with the UCL Sans .otf files> <path to this folder>/build.sh talk.tex
# Needs Docker only. The theme and the repository's logo/ are found via TEXINPUTS, so decks need no copies.
# Speaker notes become <deck>.pdfpc, for pdfpc; that step needs python3 on the host.
set -eu

tex=${1:?usage: build.sh talk.tex}
theme=$(cd "$(dirname "$0")" && pwd)
repo=$(dirname "$theme")
fonts=${UCL_SANS_DIR:?set UCL_SANS_DIR to a folder holding the UCL Sans .otf files (UCL brand resources)}
fonts=$(cd "$fonts" && pwd)

docker run --rm --network none -u "$(id -u):$(id -g)" -e HOME=/tmp \
  -e TEXINPUTS=/theme//: \
  -v "$repo":/theme:ro \
  -v "$fonts":/usr/local/share/fonts/ucl-sans:ro \
  -v "$PWD":/src -w /src \
  texlive/texlive:latest latexmk -lualatex -interaction=nonstopmode -halt-on-error "$tex"

log=${tex%.tex}.log
pdf=${tex%.tex}.pdf
notes=${tex%.tex}.notes
# Content off the bottom, titles too long for the header, missing alt text
grep -E 'Overfull \\vbox|Overheight header|Package tagpdf Warning' "$log" || true

# Speaker notes (\speakernote) for the pdfpc presenter console; overwrites any notes edited in pdfpc
if [ -f "$notes" ]; then python3 -I "$theme/notes2pdfpc.py" "$notes"; fi

docker run --rm -v "$PWD":/data:ro verapdf/cli:latest --flavour ua2 --format text "/data/$pdf" 2>/dev/null
