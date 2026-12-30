# Production and export

Use this when the author asks to prepare a paperback, hardcover, ebook,
digital reading copy, or webnovel release. Start from the approved
manuscript and the intended reader's format. When a printer, retailer,
or serial platform is named, check its current official specifications.
If the destination is undecided, produce a review copy and record which
specifications need confirmation.

## Prepare the edition

1. Identify the book, approved revision, edition, language, author
   credit, and destination. Check volume and chapter order, title
   consistency, scene breaks, and the inclusion of approved front and
   back matter. Use the author's approved metadata, synopsis, credits,
   and artwork. Confirm permissions, edition identifiers and disclosures
   where the destination requires them.
2. In a managed project, use `books/<book>/raw/` as the manuscript
   source. Run `plotloom export . --book book-01` for Markdown, DOCX,
   EPUB and PDF reading copies under the book's `outputs/` directory.
   Use DOCX or Markdown as a handoff to layout or ebook tooling. For a
   standalone story, use the author's approved text directly.
3. Proof the actual generated files in reading order. Compare chapter
   openings, scene breaks, italics, special characters and the final
   paragraph against the manuscript. Record the source revision,
   format, checks completed and any defects in the handoff. Route text
   corrections through the author and regenerate affected editions.

## Print edition (hard copy)

- Confirm trim size, binding, bleed, paper and gutter with the printer.
  Typeset the interior for those specs. Decide chapter starts, folios,
  running heads, and the treatment of blanks and scene breaks. Check
  margins, widows and orphans, glyphs, and image quality.
- Lock the interior page count before building the full cover from the
  printer's template. Check front, spine, back, bleed, safe areas and
  barcode placement if applicable. Paperback and hardcover templates
  can differ even at the same trim.
- Deliver the interior PDF and cover files the printer requests.
  Preflight against its PDF standard and font and color requirements.
  Inspect a physical proof before approving the print run. Plotloom's
  built-in PDF is a basic reading proof with limited character support.

## Digital edition (soft copy)

- Use DOCX for an editable handoff, PDF for a fixed-page review, and
  reflowable EPUB for ordinary prose ebooks. For release EPUB, use
  ebook tooling to check or add title, creator, language, identifier,
  cover, chapter navigation, semantic headings and accessibility
  details such as alt text where applicable.
- Run EPUBCheck for EPUB and open the result on representative readers.
  Check the table of contents, font resizing, dark mode, scene breaks,
  chapter links and cover. Check the retailer preview when available.
  Attach the actual validation result if claiming the file passed.

## Webnovel

- Run `plotloom export . --book book-01 --format webnovel` for
  `outputs/webnovel.zip`. It holds UTF-8 Markdown chapter bodies
  with scene separators and a manifest mapping upload order to source
  chapters. Treat one source chapter as one upload by default. If
  platform limits require a split, choose a natural turn and check
  the new ending against the next opening.
- Prepare the series title, synopsis, cover, tags, warnings and any
  author notes separately from the prose. Set the release order,
  time zone, cadence and buffer from the chapters actually ready.
- Preview a short and a long chapter on mobile. Check pasted formatting,
  scene breaks, navigation, and whether each installment earns its
  ending. A finale can deliver closure while leaving a larger arc open.
  Hand over the pack and release notes for author approval before any
  upload or scheduling.
