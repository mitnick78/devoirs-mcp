from typing import Literal
from pydantic import BaseModel, Field

Level = Literal[
    "CP", "CE1", "CE2", "CM1", "CM2", "6e", "5e", "4e", "3e",
    "2nde", "1re", "Terminale", "Supérieur",
]

class Exercise(BaseModel):
    """One exercise of a worksheet or a test."""

    instruction: str = Field(description="What the student must do.")
    title: str | None = Field(default=None, description="Short optional title, e.g. 'Calcul mental'.")
    questions: list[str] = Field(default_factory=list, description="Sub-questions a), b), c)...")
    answers: list[str] = Field(default_factory=list, description="One answer per question, same order (for the answer key).")
    answer_lines: int = Field(default=1, ge=0, le=10, description="Dotted lines left to answer each question.")
    points: float | None = Field(default=None, ge=0, description="Points for this exercise (tests only).")


class Worksheet(BaseModel):
    """A worksheet: a title, a level, a subject and a list of exercises."""

    level: Level
    subject: str
    title: str
    exercises: list[Exercise] = Field(min_length=1)

class Document(BaseModel):
    """Fields shared by every document."""

    level: Level
    subject: str
    title: str

class Test(Worksheet):
    """A graded test: a worksheet with a duration and points per exercise."""

    duration: str | None = Field(default=None, description="e.g. '45 min'.")

    @property
    def total_points(self) -> float:
        return sum(exercise.points or 0 for exercise in self.exercises)


class LessonSection(BaseModel):
    title: str
    content: str = Field(description="Explanation of the notion.")
    examples: list[str] = Field(default_factory=list)


class Lesson(Document):
    """A lesson: goals, numbered sections with examples, and a summary box."""

    goals: list[str] = Field(default_factory=list)
    sections: list[LessonSection] = Field(min_length=1)
    summary: list[str] = Field(default_factory=list, description="Key points to remember.")


class KeyPoint(BaseModel):
    title: str
    content: str


class CheatSheet(Document):
    """A one-page cheat sheet: key points, a step-by-step method, an example and common mistakes."""

    key_points: list[KeyPoint] = Field(min_length=1)
    method: list[str] = Field(default_factory=list)
    example: str | None = None
    mistakes: list[str] = Field(default_factory=list)