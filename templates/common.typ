// Shared styles and helpers, imported by every template.
#let blue = rgb("#1f4e79")
#let green = rgb("#1e7a46")
#let orange = rgb("#b45309")
#let grey = rgb("#6b7280")

// Display a text prepared by markup.py (it may contain $math$ and *bold*).
#let rich(text) = if text == none { [] } else { eval(text, mode: "markup") }

// Page style, optional content above the title (e.g. name/date box), then the title.
#let setup(data, kind, top: none, body) = {
  set document(title: data.title_plain)
  set text(lang: "fr", size: 12pt)
  set page(
    paper: "a4",
    margin: 2cm,
    header: text(size: 9pt, fill: grey)[#data.subject — #data.level #h(1fr) #kind],
    footer: align(center, text(size: 9pt, fill: grey, context counter(page).display("1 / 1", both: true))),
  )
  top
  align(center, text(size: 20pt, weight: "bold", fill: blue, rich(data.title)))
  body
}

#let box-note(title, body, color: blue) = block(
  width: 100%, inset: 10pt, radius: 3pt, breakable: true,
  fill: color.lighten(90%), stroke: (left: 3pt + color),
)[
  #if title != none [#text(weight: "bold", fill: color, title) \ ]
  #body
]