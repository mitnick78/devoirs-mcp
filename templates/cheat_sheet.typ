// One-page cheat sheet template.
#import "common.typ": *

#let data = json(bytes(sys.inputs.data))
#show: setup.with(data, [Fiche pratique])

#grid(
  columns: (1fr, 1fr), gutter: 8pt,
  ..data.key_points.map(point => box-note(rich(point.title), rich(point.content))),
)

#if data.method.len() > 0 {
  box-note([Méthode pas à pas], enum(..data.method.map(rich)), color: green)
}
#if data.example != none {
  box-note([Exemple corrigé], rich(data.example), color: grey)
}
#if data.mistakes.len() > 0 {
  box-note([Pièges à éviter], list(..data.mistakes.map(rich)), color: orange)
}

#context {
  let pages = counter(page).final().first()
  if pages > 1 {
    panic("the cheat sheet is " + str(pages) + " pages long, it must fit on one page. Shorten the texts (fewer key points or shorter sentences) and try again")
  }
}