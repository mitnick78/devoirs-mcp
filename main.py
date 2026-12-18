from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from curriculum import get_notions, list_available, search_level
from models import CheatSheet, Exercise, KeyPoint, Lesson, LessonSection, Level, Test, Worksheet
from pdf import RenderError, render_pdf

TEXT_FORMAT = (
    "Text format: write math between dollars in Typst syntax ($1/2$, $x^2$, $3 times 4$, "
    "$sqrt(2)$, $a != b$, $A B$ with a space between single letters), **bold** for bold, and a line break for a new line."
)

mcp = FastMCP("devoirs", instructions="Create French school documents as PDF, from CP to Terminale. The level given by the user always wins over find_level. "  + TEXT_FORMAT)


def pdf_tool(function):
    """Register a tool and append the text format rules to its description."""
    return mcp.tool(description=f"{function.__doc__.strip()}\n\n{TEXT_FORMAT}")(function)


def render(*args, **kwargs) -> str:
    """Render a PDF and turn render errors into errors Claude can read and fix."""
    try:
        return str(render_pdf(*args, **kwargs))
    except RenderError as error:
        raise ToolError(str(error)) from error


@mcp.tool
def find_level(topic: str) -> list[dict]:
    """Find which French school level(s) a topic is taught in (CP to Terminale).

    Only use this tool when the user did NOT give the level. If the user names a level
    (e.g. 'pour un CE1'), always use that level, even if this tool suggests another one.
    Returns matching levels, best match first. If nothing matches, estimate the level yourself.
    """
    return search_level(topic)


@pdf_tool
def create_exercises(level: Level, subject: str, title: str, exercises: list[Exercise]) -> dict:
    """Create a worksheet of exercises for a student, as two PDFs: the worksheet and its answer key.

    Write the exercises in French, adapted to the student's level.
    Order them from easiest to hardest. Fill in the answers for the answer key.
    """
    worksheet = Worksheet(level=level, subject=subject, title=title, exercises=exercises)
    return {
        "worksheet_pdf": render("worksheet.typ", worksheet, {"answer_key": False}),
        "answer_key_pdf": render("worksheet.typ", worksheet, {"answer_key": True}, suffix="-corrige"),
    }


@pdf_tool
def create_test(
    level: Level, subject: str, title: str, exercises: list[Exercise], duration: str | None = None
) -> dict:
    """Create a graded test (contrôle) with points per exercise, as two PDFs: the test and its answer key.

    To redo an existing test: keep the same structure, skills, difficulty and points,
    but change the numbers, texts and situations.
    """
    test = Test(level=level, subject=subject, title=title, exercises=exercises, duration=duration)
    extra = {"duration": duration, "total_points": test.total_points}
    return {
        "test_pdf": render("worksheet.typ", test, extra | {"answer_key": False}),
        "answer_key_pdf": render("worksheet.typ", test, extra | {"answer_key": True}, suffix="-corrige"),
        "total_points": test.total_points,
    }


@pdf_tool
def create_lesson(
    level: Level,
    subject: str,
    title: str,
    sections: list[LessonSection],
    goals: list[str] | None = None,
    summary: list[str] | None = None,
) -> dict:
    """Create a lesson PDF: goals, numbered sections with examples, and a 'À retenir' box.

    Use it to write the lesson that goes with a test. Adapt the vocabulary to the student's age.
    """
    lesson = Lesson(
        level=level, subject=subject, title=title, sections=sections, goals=goals or [], summary=summary or []
    )
    return {"lesson_pdf": render("lesson.typ", lesson)}


@pdf_tool
def create_cheat_sheet(
    level: Level,
    subject: str,
    title: str,
    key_points: list[KeyPoint],
    method: list[str] | None = None,
    example: str | None = None,
    mistakes: list[str] | None = None,
) -> dict:
    """Create a one-page cheat sheet (fiche pratique) from a lesson:
    key points, a step-by-step method, a worked example and common mistakes.
    """
    sheet = CheatSheet(
        level=level, subject=subject, title=title, key_points=key_points,
        method=method or [], example=example, mistakes=mistakes or [],
    )
    return {"cheat_sheet_pdf": render("cheat_sheet.typ", sheet)}


@mcp.resource("curriculum://available")
def available_curriculum() -> dict[str, list[str]]:
    """Subjects and levels available in the curriculum."""
    return list_available()


@mcp.resource("curriculum://{subject}/{level}")
def curriculum_notions(subject: str, level: str) -> list[str]:
    """Official notions for one subject and one level, e.g. curriculum://math/CE1."""
    return get_notions(subject, level)

# --- Prompts: ready-made scenarios for the user ---------------------------------


@mcp.prompt
def lesson_to_exercises(lesson: str, level: str = "") -> str:
    """Turn a lesson into a worksheet with its answer key."""
    level_hint = f" for a {level} student" if level else ""
    return (
        f"Here is a lesson{level_hint}:\n\n{lesson}\n\n"
        "1. If the level is not given, use find_level to find it.\n"
        "2. Write 4 to 6 exercises, from easiest to hardest, that cover the whole lesson.\n"
        "3. Call create_exercises with the answers, then give me the paths of the PDFs.\n"
        "Write everything in French."
    )


@mcp.prompt
def redo_test(test: str) -> str:
    """Create a new version of an existing test: same skills, different data."""
    return (
        f"Here is a test:\n\n{test}\n\n"
        "1. Find the level (find_level) and the skills being assessed.\n"
        "2. Write an equivalent test: same structure, difficulty and points, "
        "but different numbers, texts and situations.\n"
        "3. Call create_test with the answers. Write everything in French."
    )


@mcp.prompt
def test_to_lesson(test: str) -> str:
    """Write the lesson a student needs to succeed at a test."""
    return (
        f"Here is a test:\n\n{test}\n\n"
        "1. Find the level (find_level) and the notions the test requires.\n"
        "2. Write the lesson that explains them, with examples and a summary.\n"
        "3. Call create_lesson. Write everything in French."
    )


@mcp.prompt
def lesson_to_cheat_sheet(lesson: str) -> str:
    """Summarize a lesson as a one-page cheat sheet."""
    return (
        f"Here is a lesson:\n\n{lesson}\n\n"
        "Turn it into a one-page cheat sheet: 2 to 4 key points, a step-by-step method, "
        "a worked example and common mistakes. Call create_cheat_sheet. Write everything in French."
    )

if __name__ == "__main__":
    mcp.run()