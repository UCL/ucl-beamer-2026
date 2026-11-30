# UCL 2026 theme for ltx-talk: tagged, accessible slides

The same UCL 2026 look as the Beamer theme in this repository, for the [`ltx-talk`](https://ctan.org/pkg/ltx-talk) class, so that slides build to a **tagged PDF (PDF/UA-2)**: screen readers get headings, lists, tables, link targets and alt text.

Why a second theme: Beamer cannot produce tagged output.
Since TeX Live 2026 it stops with "The beamer class is not compatible with \DocumentMetadata" and points to `ltx-talk`, Joseph Wright's presentation class built for the LaTeX tagging project.
ltx-talk cannot load Beamer themes, so the look is re-implemented here with ltx-talk's templates and a page-background hook, ported from the Beamer theme at commit `866c2fa`.

## Files

- `talkthemeUCL2026.sty`: the theme. It uses the logos in the repository's `logo/` folder.
- `sample-presentation.tex` and `.pdf`: one frame per feature, and the regression test.
- `build.sh`: builds a deck in Docker and validates it with veraPDF.
- `notes2pdfpc.py`: turns a deck's speaker notes into a `.pdfpc` file; `build.sh` runs it.

## Requirements

- **ltx-talk 0.6.10 or later** (2026-10-13); older versions get a warning and are untested.
  `texlive/texlive:latest` has it from the 2026-10-18 image on; `docker pull` if yours is older.
- **LuaLaTeX.**
- **UCL Sans** (or Aptos as a fallback), as for the Beamer theme; see the [main README](../README.md#fonts).
  UCL Sans is not in this repository: UCL licenses it to staff and students only.

## Use

```latex
\DocumentMetadata{lang=en-GB, pdfstandard=ua-2, pdfversion=2.0, tagging=on}
\documentclass[frame-title-arg]{ltx-talk}
\usepackage{talkthemeUCL2026}
\title{...}
\author{...}
\institute{...}   % optional, bottom of the title slide
\date{...}
\hypersetup{pdftitle={...}, pdfdisplaydoctitle=true}   % pdftitle needed if \title contains \\
\begin{document}
\maketitle
\sectionframe{First part}        % H1 heading, bookmark, and a dark divider slide
\begin{frame}{A frame title}     % H2 heading
  ...
\end{frame}
\end{document}
```

**With a local TeX Live:** copy `talkthemeUCL2026.sty` and the repository's `logo/` folder next to your `.tex` (or install both into your texmf tree, as in the main README), install UCL Sans as a system font, and build with `lualatex` or `latexmk -lualatex`.

**With Docker**, from the deck's own folder:

```sh
UCL_SANS_DIR=~/fonts/ucl-sans <path to this repository>/ltx-talk/build.sh talk.tex
```

`UCL_SANS_DIR` is a folder holding the UCL Sans `.otf` files; it is mounted into the container, so nothing is installed.
The theme and logos are found through `TEXINPUTS`, so nothing needs copying into the deck's folder.
The script builds with `latexmk -lualatex` in `texlive/texlive:latest` with no network, prints layout and tagging warnings, and ends with [veraPDF](https://verapdf.org/)'s verdict, which must be `PASS`.

## Speaker notes

ltx-talk has no `\note` yet ([ltx-talk#156](https://github.com/josephwright/ltx-talk/issues/156)), so the theme provides `\speakernote{...}` for the [pdfpc](https://pdfpc.github.io/) presenter console: current and next slide, notes and a timer on the laptop, the slides on the projector.

```latex
\begin{frame}{A frame title}
  ...
  \speakernote{What to say here; \emph{emphasis} works.}
  \speakernote{A second note: several on one slide become a list.}
\end{frame}
\sectionframe{Next part}
\speakernote{Outside a frame, a note goes with the slide just shown (title, section and other macro-made slides).}
```

- The theme writes the notes to `<deck>.notes`; `build.sh` turns that into `<deck>.pdfpc` (Markdown notes) with `notes2pdfpc.py`, which needs `python3`.
  Without `build.sh`, run `python3 notes2pdfpc.py talk.notes` after LaTeX.
  Nothing of the notes goes into the PDF or its tags, so they cost nothing for PDF/UA-2.
- Every overlay step of a frame gets the frame's notes.
- Notes are LaTeX: `\%`, `\&` as usual. `\emph`, `\textbf`, `\alert`, `\texttt`, `\\` and `\par` are translated; any other command is reported and left as it is.
- pdfpc reads `<deck>.pdfpc` from beside `<deck>.pdf`, so copy or share both.
  Notes edited in pdfpc itself are lost on the next build: edit the `.tex`.
- On macOS, [BetterDisplay](https://github.com/waydabber/BetterDisplay) adds a virtual second screen: for rehearsing the two-screen layout without a projector, and in Teams, where you share the virtual screen with the slides and keep pdfpc's presenter view on your own.

## Writing for accessibility

veraPDF checks structure, not sense; these are on the author.

- **Alt text** for anything whose meaning is in a picture: `\begin{tikzpicture}[alt={...}]` or `\includegraphics[alt={...}]{...}`.
  Decorative graphics get `artifact` instead.
  A TikZ box that only holds text needs neither; its text is tagged as text.
- **Tables with a header row**: `\tagpdfsetup{table/header-rows=1}` inside the frame.
- **Prose, not maths**: write →, ≥ or words rather than `$\rightarrow$`; maths becomes MathML and reads worse.
- **Builds** (`\pause`, `\only`) are fine: only the complete slide is tagged, so nothing is read twice.
- **Colour** never as the only signal; the palette's dark colours all pass WCAG AA on white.

## Differences from Beamer

- The `frame-title-arg` class option is what makes `\begin{frame}{Title}` work.
- Frame options are key-value: `[vertical-alignment=center]`, not `[c]`, `[t]` or `[plain]`; frames are top-aligned by default here.
- Columns take `[t]`, `[c]` or `[b]`, not `[T]`.
- No `\usetheme`, `\setbeamertemplate`, `\setbeamercolor`, frame subtitles or navigation symbols.
- `\appendix` works and keeps later frames out of the main sequence.
- Headings: `\section` is H1 and frame titles are H2 (ltx-talk's default H4 is remapped, as this theme has no subsections).

## Theme details

- Page 33.867 × 19.05 cm, the size of the UCL PowerPoint template, as in the Beamer theme.
- `\normalsize` 24pt, `\small` 18pt, `\footnotesize` 16pt, frame titles 36pt; hyphenation off.
- Colours: `darkpurple`, `brightpurple`, `midpurple`, `lightpurple`, `palepurple`, `heritageblue`, `offwhite`; chart palette `darkblue`, `darkorange`, `darkfuchsia`, `darktealgreen`, `blue`, `orange`, `fuchsia`, `tealgreen`.
  `\alert` is `darkorange`.
- The stripe and logo are drawn at shipout, outside the tag tree; title and section slides switch to the dark background with `\ucldarkpage`.

## Upstream to watch

ltx-talk is pre-1.0, and the theme reads a few of its internals (marked in the `.sty`), so recheck after ltx-talk updates.
A logo slot and configurable headers are planned after the LaTeX November 2026 release ([ltx-talk#188](https://github.com/josephwright/ltx-talk/issues/188), [ltx-talk#240](https://github.com/josephwright/ltx-talk/issues/240)); once they land, the background hook here can give way to them.
