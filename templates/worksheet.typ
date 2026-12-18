// Worksheet and test template (with or without answer key).
#import "common.typ": *

#let data = json(bytes(sys.inputs.data))
#let answer-key = data.answer_key
#let is-test = "duration" in data
#let kind = if answer-key [Corrigé] else if is-test [Devoir] else [Exercices]

#let answer-lines(count) = {
  for _ in range(count) {
    v(1em)
    line(length: 100%, stroke: (paint: luma(170), dash: "dotted"))
  }
}

#let student-box = if not answer-key {
  block(width: 100%, stroke: 0.5pt + grey, inset: 8pt, radius: 3pt)[
    Nom : #box(width: 1fr, repeat[.]) #h(1em) Date : #box(width: 1fr, repeat[.])
    #if is-test [#h(1em) *Note :* #h(2em) / #data.total_points]
  ]
}

#show: setup.with(data, kind, top: student-box)

#if is-test and data.duration != none [
  #align(center, text(fill: grey)[Durée : #data.duration])
]

#for (index, exercise) in data.exercises.enumerate() {
  block(above: 1.4em)[
    #text(weight: "bold", fill: blue)[Exercice #(index + 1)]
    #if exercise.title != none [ — *#rich(exercise.title)*]
    #if exercise.points != none [#h(1fr) #text(fill: grey)[(#exercise.points pts)]]
    \
    #rich(exercise.instruction)
  ]
  if exercise.questions.len() > 0 {
    enum(numbering: "a)", ..exercise.questions.enumerate().map(((i, question)) => {
      rich(question)
      if answer-key and i < exercise.answers.len() {
        text(fill: green)[ #sym.arrow.r #rich(exercise.answers.at(i))]
      } else if not answer-key {
        answer-lines(exercise.answer_lines)
      }
    }))
  } else if answer-key {
    for answer in exercise.answers { text(fill: green)[#sym.arrow.r #rich(answer)] }
  } else {
    answer-lines(exercise.answer_lines)
  }
}