// Look and helpers shared by the handbook and the cheat sheet.
#let navy = rgb("#1E3A5F")
#let amber = rgb("#B45309")
#let gold = rgb("#F59E0B")
#let slate = rgb("#475569")
#let pale = rgb("#F1F5F9")
#let line-color = rgb("#CBD5E1")
#let green = rgb("#047857")
#let blue = rgb("#1D4ED8")
#let red = rgb("#B91C1C")
#let sans = ("Segoe UI", "Noto Sans", "DejaVu Sans")
#let mono = ("Cascadia Mono", "Consolas", "DejaVu Sans Mono")

// ---- index entries: #ix("term") marks a page for the index
#let ix(..terms) = for t in terms.pos() [#metadata(t)<ix>]

#let make-index() = context {
  let found = (:)
  for m in query(<ix>) {
    let page = counter(page).at(m.location()).first()
    let list = found.at(m.value, default: ())
    if not list.any(e => e.page == page) { list.push((page: page, loc: m.location())) }
    found.insert(m.value, list)
  }
  let letter = ""
  for term in found.keys().sorted(key: k => lower(k)) {
    let first = upper(term.first())
    if first != letter {
      letter = first
      block(above: 10pt, below: 4pt, sticky: true, text(weight: "bold", fill: navy, size: 11pt, letter))
    }
    block(above: 3pt, below: 3pt, par(hanging-indent: 10pt, {
      term
      h(5pt)
      found.at(term).map(e => link(e.loc, str(e.page))).join(", ")
    }))
  }
}

// ---- small labels
#let tag(body, color: slate) = box(fill: color, radius: 3pt, inset: (x: 5pt, y: 2pt), outset: (y: 1pt),
  text(fill: white, size: 7.5pt, weight: "bold", body))
#let android = tag(color: green)[ANDROID / TERMUX]
#let windows = tag(color: blue)[WINDOWS / POWERSHELL]
#let linux = tag(color: rgb("#6D28D9"))[LINUX]
#let both = tag(color: slate)[ANDROID AND WINDOWS]
#let level(n) = tag(color: (green, blue, amber, rgb("#9A3412"), red).at(n - 1))[LEVEL #n]
#let stars(n) = {
  let names = ("Easy", "Easy", "Medium", "Advanced", "Expert")
  for i in range(5) { box(baseline: 0pt, circle(radius: 2.6pt, fill: if i < n { gold } else { line-color })); h(2pt) }
  h(2pt)
  text(size: 8.5pt, names.at(n - 1))
}

// ---- callouts
#let callout(title, body, color: navy) = block(width: 100%, stroke: (left: 3pt + color), fill: color.lighten(93%),
  inset: (left: 11pt, right: 10pt, y: 8pt), above: 11pt, below: 11pt, breakable: false, {
    text(weight: "bold", fill: color, title)
    parbreak()
    body
  })
#let tip(body) = callout("Good to know", body, color: green)
#let warn(body) = callout("Careful", body, color: amber)
#let danger(body) = callout("Safety", body, color: red)
#let untested(body) = callout("Not tested on a real printer", body, color: rgb("#6D28D9"))

// ---- code
#let code-box(body, title: none, color: navy) = block(width: 100%, above: 9pt, below: 9pt, stroke: 0.6pt + line-color,
  radius: 4pt, clip: false, {
    if title != none {
      block(width: 100%, fill: color, inset: (x: 8pt, y: 4pt), below: 0pt, sticky: true,
        radius: (top: 4pt), text(fill: white, size: 8pt, font: mono, title))
    }
    block(width: 100%, fill: pale, inset: 8pt, above: 0pt, radius: (bottom: 4pt), body)
  })
#let src(path, lang: "python", size: 7.4pt) = code-box(title: path,
  { set text(size: size); set par(leading: 0.42em); raw(read("../" + path).replace("\r", ""), lang: lang, block: true) })
#let out(path, lines: none, from: 0) = {
  let t = read("../" + path).replace("\r", "").trim("\n")
  if lines != none { t = t.split("\n").slice(from, calc.min(from + lines, t.split("\n").len())).join("\n") }
  code-box(title: "Output", color: slate, { set text(size: 7.4pt); set par(leading: 0.42em); raw(t, block: true) })
}
#let result(body) = code-box(title: "Output", color: slate, { set text(size: 7.8pt); set par(leading: 0.42em); body })

// ---- command box: where, command, what it does, what you see, what can go wrong
#let cmd(where, command, does, see: none, fail: none) = block(width: 100%, stroke: 0.6pt + line-color, radius: 4pt,
  above: 9pt, below: 9pt, breakable: false, {
    block(width: 100%, fill: pale, inset: 8pt, radius: (top: 4pt), below: 0pt, {
      where
      v(3pt)
      { set text(size: 8.4pt); command }
    })
    block(inset: 8pt, above: 0pt, {
      set text(size: 9pt)
      grid(columns: (62pt, 1fr), row-gutter: 5pt,
        text(fill: slate, weight: "bold")[Does], does,
        ..if see != none { (text(fill: green, weight: "bold")[You see], see) },
        ..if fail != none { (text(fill: red, weight: "bold")[If not], fail) })
    })
  })

// ---- tables
#let tbl(columns, ..cells, size: 8.4pt) = {
  let c = cells.pos()
  let n = if type(columns) == int { columns } else { columns.len() }
  block(above: 10pt, below: 12pt, { set text(size: size); set par(justify: false, leading: 0.5em)
    table(columns: columns, stroke: (x, y) => (bottom: 0.5pt + line-color), inset: (x: 5pt, y: 4.5pt),
      align: left + top, fill: (x, y) => if y == 0 { navy },
      table.header(..c.slice(0, n).map(h => text(fill: white, weight: "bold", h))),
      ..c.slice(n)) })
}

// ---- diagrams
#let node(body, fill: white, color: navy, width: 100%, height: auto) = rect(width: width, height: height, radius: 4pt,
  stroke: 1pt + color, fill: fill, inset: 6pt, align(center + horizon, text(size: 8.2pt, body)))
#let arrow-right(label: none) = align(center + horizon, stack(dir: ttb, spacing: 2pt,
  text(size: 6.8pt, fill: slate, label), text(size: 14pt, fill: amber, sym.arrow.r)))
#let flow(..steps) = {
  let s = steps.pos()
  block(above: 12pt, below: 12pt, breakable: false, grid(columns: range(2 * s.len() - 1).map(i => if calc.even(i) { 1fr } else { 17pt }),
    align: horizon, ..s.enumerate().map(((i, x)) => if i == 0 { (node(x, fill: pale),) } else {
      (arrow-right(), node(x, fill: pale)) }).flatten()))
}
#let fig(body, caption) = figure(body, caption: caption, kind: image)

// ---- repeated structures
#let trouble(rows) = {
  for r in rows {
    block(breakable: false, width: 100%, above: 10pt, below: 10pt, stroke: (top: 1.5pt + navy), inset: (top: 6pt), {
      text(weight: "bold", size: 10.5pt, r.at(0))
      set text(size: 8.8pt)
      set par(justify: false)
      v(2pt)
      grid(columns: (1fr, 1fr), column-gutter: 14pt, row-gutter: 7pt,
        [#text(fill: slate, weight: "bold")[Possible causes] \ #r.at(1)],
        [#text(fill: slate, weight: "bold")[How to find out] \ #r.at(2)],
        [#text(fill: slate, weight: "bold")[What to do] \ #r.at(3)],
        [#text(fill: slate, weight: "bold")[Check the result] \ #r.at(4)])
    })
  }
}

// ---- document set-up
#let part(title, blurb) = {
  pagebreak(weak: true)
  page(fill: navy, header: none, footer: none, margin: 1.1in, {
    set text(fill: white)
    v(1fr)
    heading(level: 1, outlined: true, bookmarked: true, numbering: none, supplement: "part", title)
    v(10pt)
    text(size: 13pt, blurb)
    v(2fr)
  })
}

#let setup(title: "", body) = {
  set document(title: title)
  set page(paper: "us-letter", margin: (x: 0.85in, top: 0.9in, bottom: 0.85in), numbering: "1",
    header: context {
      let here-page = here().page()
      let chapters = query(heading.where(level: 2)).filter(h => h.location().page() <= here-page)
      if chapters.len() > 0 and here-page > 2 {
        set text(size: 8pt, fill: slate)
        [3D Printing Development Lab #h(1fr) #chapters.last().body]
        v(-6pt)
        line(length: 100%, stroke: 0.4pt + line-color)
      }
    },
    footer: context align(center, text(size: 8.5pt, fill: slate, counter(page).display())))
  set text(font: sans, size: 9.8pt, lang: "en", hyphenate: false)
  set par(leading: 0.62em, spacing: 0.95em)
  set list(indent: 4pt, body-indent: 6pt, spacing: 0.6em)
  set enum(indent: 4pt, body-indent: 6pt, spacing: 0.65em)
  set heading(numbering: (..n) => {
    let p = n.pos()
    if p.len() == 2 { str(p.at(1)) } else if p.len() == 3 { str(p.at(1)) + "." + str(p.at(2)) }
  })
  show heading.where(level: 1): it => block(below: 12pt, text(size: 34pt, it.body))
  show heading.where(level: 2): it => {
    pagebreak(weak: true)
    block(below: 14pt, above: 0pt, {
      if it.numbering != none {
        text(size: 10pt, fill: amber, weight: "bold")[CHAPTER #counter(heading).display()]
        v(-4pt)
      }
      text(size: 23pt, fill: navy, weight: "bold", it.body)
      v(-8pt)
      line(length: 60pt, stroke: 2.5pt + gold)
    })
  }
  show heading.where(level: 3): it => block(above: 18pt, below: 8pt, sticky: true,
    text(size: 14pt, fill: navy, weight: "bold", it))
  show heading.where(level: 4): it => block(above: 13pt, below: 6pt, sticky: true,
    text(size: 10.8pt, fill: amber, weight: "bold", it.body))
  show link: it => if type(it.dest) == str { text(fill: blue, it) } else { it }
  show raw: set text(font: mono)
  show raw.where(block: false): set text(size: 1.12em)
  show raw.where(block: true): set text(size: 1.22em)
  show raw.where(block: false): it => highlight(fill: pale, extent: 1.5pt, top-edge: 0.95em, bottom-edge: -0.25em, it)
  show figure.caption: set text(size: 8.5pt, fill: slate)
  show figure: set block(breakable: false, above: 12pt, below: 12pt)
  body
}
