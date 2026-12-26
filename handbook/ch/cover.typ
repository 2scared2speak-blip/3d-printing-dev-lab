#import "../lib.typ": *
#page(fill: navy, margin: 0pt, header: none, footer: none, {
  place(top + left, dx: 0.9in, dy: 1.0in, rect(width: 60pt, height: 4pt, fill: gold))
  place(top + left, dx: 0.9in, dy: 1.25in, block(width: 6.7in, {
    text(fill: white, size: 40pt, weight: "bold")[3D Printing \ Development Lab]
    v(2pt)
    text(fill: gold, size: 21pt)[From Android Terminal to Creality K2]
    v(6pt)
    text(fill: white, size: 12.5pt)[An illustrated guide to Termux, Python, GitHub, CAD, automation and multicolour 3D printing]
  }))
  place(bottom + left, dy: 0pt, block(width: 100%, fill: white, inset: (x: 0.9in, y: 0.45in), {
    grid(columns: (1fr, 1fr, 1fr), gutter: 16pt, align: center + horizon,
      ..("p10", "p24", "p17", "p12", "x02_gyroid", "p08").map(n => image("../../previews/" + n + ".png", height: 1.45in, fit: "contain")))
    v(8pt)
    text(fill: slate, size: 9.5pt)[Edition of 25 December 2026 · 25 printable projects · complete source code · every program tested without a physical printer, see section 1.3]
  }))
})
#counter(page).update(1)
#set page(numbering: "i")
#[
  #show outline.entry.where(level: 1): it => { v(10pt, weak: true); text(weight: "bold", fill: navy, size: 11pt, it) }
  #show outline.entry.where(level: 2): it => { v(5pt, weak: true); it }
  #set text(size: 9.3pt)
  #text(size: 23pt, fill: navy, weight: "bold")[Contents]
  #v(6pt)
  #outline(title: none, depth: 2, indent: 10pt)
]
#pagebreak()
#text(size: 17pt, fill: navy, weight: "bold")[Contents in detail]
#v(4pt)
#[
  #set text(size: 7.8pt)
  #show outline.entry.where(level: 2): it => { v(5pt, weak: true); strong(it) }
  #columns(2, gutter: 20pt, outline(title: none, depth: 3, indent: 8pt,
    target: heading.where(level: 2, outlined: true).or(heading.where(level: 3, outlined: true))))
]
#pagebreak()
#set page(numbering: "1")
#counter(page).update(1)
