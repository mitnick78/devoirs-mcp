// Lesson template.
#import "common.typ": *

#let data = json(bytes(sys.inputs.data))
#show: setup.with(data, [Leçon])

#if data.goals.len() > 0 {
  box-note([Objectifs], list(..data.goals.map(rich)))
}

#for (index, section) in data.sections.enumerate() {
  heading(level: 2, text(fill: blue)[#(index + 1). #rich(section.title)])
  rich(section.content)
  for example in section.examples {
    block(inset: (left: 10pt), stroke: (left: 1.5pt + grey))[_Exemple :_ #rich(example)]
  }
}

#if data.summary.len() > 0 {
  v(1em)
  box-note([À retenir], list(..data.summary.map(rich)), color: green)
}