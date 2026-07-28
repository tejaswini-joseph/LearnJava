#!/usr/bin/env python3
"""
LearnJava — a terminal streak-based Java learning app.

Practice quizzes, flashcards, and "predict the output" code challenges.
Build a daily streak (like Duolingo) tracked with a little coffee mug,
since Java's own logo is a steaming cup. Progress persists between runs
in ~/.learnjava_progress.json.

Run:
    pip install rich
    python3 learn_java_cli.py
"""

import json
import sys
from datetime import date, timedelta
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich.syntax import Syntax
from rich.align import Align
from rich.text import Text
from rich import box

console = Console()

STORAGE_PATH = Path.home() / ".learnjava_progress.json"

XP_PER_QUIZ_CORRECT = 10
XP_PER_FLASHCARD = 4
XP_PER_CHALLENGE = 12
LEVEL_STEP = 120

RED = "#c74634"
GOLD = "#e3a857"
TEAL = "#3e7c74"
CREAM = "#f6ecdd"

# ---------------------------------------------------------------
# Content — same curriculum as the web version: four quiz units,
# a flashcard deck, and a mixed set of code challenges.
# ---------------------------------------------------------------

UNITS = [
    {
        "id": "vars",
        "title": "Variables & Data Types",
        "blurb": "final, primitives, and how Java stores a value",
        "questions": [
            {
                "q": "Which keyword declares a variable that can't be reassigned?",
                "options": ["const", "final", "static", "readonly"],
                "answer": 1,
                "difficulty": "easy",
            },
            {
                "q": "What is the size of an int in Java?",
                "options": ["8 bits", "16 bits", "32 bits", "64 bits"],
                "answer": 2,
                "difficulty": "easy",
            },
            {
                "q": "Which line correctly declares a double named price?",
                "options": [
                    "double price = 9.99;",
                    "int price = 9.99;",
                    "Double price := 9.99;",
                    'var price = "9.99";',
                ],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "What does a char store in Java?",
                "options": [
                    "A single Unicode character",
                    "A string of characters",
                    "A boolean value",
                    "A memory address",
                ],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "What is the default value of an uninitialized int instance field?",
                "options": ["0", "null", "undefined", "-1"],
                "answer": 0,
                "difficulty": "medium",
            },
            {
                "q": "Which type should you use for precise currency calculations, and why?",
                "options": [
                    "BigDecimal, because double/float have binary rounding errors",
                    "double, because it's the standard for money",
                    "float, because it uses less memory",
                    "long, because currency should be an integer type",
                ],
                "answer": 0,
                "difficulty": "hard",
            },
        ],
    },
    {
        "id": "flow",
        "title": "Control Flow",
        "blurb": "loops, branches, and the modulo operator",
        "questions": [
            {
                "q": "Which loop guarantees its body runs at least once?",
                "options": ["do-while", "for", "while", "for-each"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "What does the % operator return?",
                "options": [
                    "The remainder of a division",
                    "The quotient",
                    "The square root",
                    "A bitwise AND",
                ],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "Which statement skips to the next loop iteration?",
                "options": ["continue", "break", "return", "pass"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "What happens in a switch statement if you omit break?",
                "options": [
                    "Execution falls through to the next case",
                    "Compilation fails",
                    "The switch exits immediately",
                    "Nothing — break is optional and has no effect",
                ],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "What is short-circuit evaluation in &&?",
                "options": [
                    "If the left side is false, the right side is never evaluated",
                    "Both sides are always evaluated",
                    "Only the right side is evaluated",
                    "It always evaluates left to right regardless of truth value",
                ],
                "answer": 0,
                "difficulty": "medium",
            },
            {
                "q": "What's wrong with using == to compare two Integer objects made with new Integer(5)?",
                "options": [
                    "It compares object references, not values, so it may return false even when values match",
                    "It always throws an exception",
                    "It always returns true",
                    "Integer objects can't use ==",
                ],
                "answer": 0,
                "difficulty": "hard",
            },
        ],
    },
    {
        "id": "oop",
        "title": "OOP Basics",
        "blurb": "classes, constructors, and inheritance",
        "questions": [
            {
                "q": "Which keyword lets a class inherit from another?",
                "options": ["extends", "implements", "inherits", "super"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "What is a constructor's primary job?",
                "options": [
                    "Initialize a new object's state",
                    "Destroy an object",
                    "Compile the class",
                    "Import a package",
                ],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "Which keyword lets a subclass call its parent's constructor?",
                "options": ["super", "this", "base", "parent"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "What is method overriding?",
                "options": [
                    "Redefining a parent method in a subclass with the same signature",
                    "Creating several methods with the same name but different parameters",
                    "Making a method private",
                    "Deleting a method",
                ],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "What does the this keyword refer to?",
                "options": [
                    "The current object instance",
                    "The parent class",
                    "A static field",
                    "The main method",
                ],
                "answer": 0,
                "difficulty": "medium",
            },
            {
                "q": "Why can't you override a static method in Java?",
                "options": [
                    "Static methods are resolved at compile time based on the reference type, not overridden polymorphically",
                    "Static methods can't be inherited at all",
                    "Only private methods can be overridden",
                    "Static methods automatically become abstract",
                ],
                "answer": 0,
                "difficulty": "hard",
            },
        ],
    },
    {
        "id": "arrays",
        "title": "Arrays & Collections",
        "blurb": "indexes, ArrayList, and Set",
        "questions": [
            {
                "q": "How do you get the length of an array named arr?",
                "options": ["arr.length", "arr.length()", "arr.size()", "len(arr)"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "Which java.util interface represents a resizable array?",
                "options": ["ArrayList", "Array", "LinkedHash", "Vector2"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "What is the index of the first element in a Java array?",
                "options": ["0", "1", "-1", "Depends on declaration"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "Which collection type does NOT allow duplicate elements?",
                "options": ["Set", "List", "ArrayList", "LinkedList"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "What's the time complexity of accessing an ArrayList element by index?",
                "options": ["O(1)", "O(n)", "O(log n)", "O(n^2)"],
                "answer": 0,
                "difficulty": "medium",
            },
            {
                "q": "Why doesn't a HashMap guarantee any iteration order?",
                "options": [
                    "Order depends on hash codes and internal bucket placement, not insertion order",
                    "It always iterates in insertion order",
                    "It always iterates in sorted key order",
                    "Order is random every single run",
                ],
                "answer": 0,
                "difficulty": "hard",
            },
        ],
    },
    {
        "id": "exceptions",
        "title": "Exceptions",
        "blurb": "try/catch, throw, and error handling",
        "questions": [
            {
                "q": "Which block contains code that might throw an exception?",
                "options": ["try", "catch", "finally", "throw"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "Which keyword is used to manually throw an exception?",
                "options": ["throw", "throws", "catch", "raise"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "What is the purpose of the finally block?",
                "options": [
                    "Code that always runs, whether or not an exception occurred",
                    "Code that only runs if no exception occurred",
                    "Code that only runs if an exception occurred",
                    "A block that catches all exceptions",
                ],
                "answer": 0,
                "difficulty": "medium",
            },
            {
                "q": "What does throws in a method signature declare?",
                "options": [
                    "The exceptions the method might propagate to its caller",
                    "A new exception type",
                    "A finally block",
                    "A default return value",
                ],
                "answer": 0,
                "difficulty": "medium",
            },
            {
                "q": "What's the difference between a checked and unchecked exception?",
                "options": [
                    "Checked exceptions must be declared or caught; unchecked (RuntimeException) don't have to be",
                    "They perform identical compile-time checks",
                    "Checked exceptions can't be caught",
                    "Unchecked exceptions can't extend Exception",
                ],
                "answer": 0,
                "difficulty": "hard",
            },
            {
                "q": "If the catch block throws a new exception, does finally still run?",
                "options": [
                    "Yes, finally still runs",
                    "No, finally is skipped",
                    "Only if the new exception is unchecked",
                    "Only in Java 8+",
                ],
                "answer": 0,
                "difficulty": "hard",
            },
        ],
    },
    {
        "id": "strings",
        "title": "String Methods",
        "blurb": "comparison, formatting, and immutability",
        "questions": [
            {
                "q": "Which method checks if two strings have the same content?",
                "options": [".equals()", "==", ".compare()", ".same()"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": "Which method returns part of a string?",
                "options": [".substring(start, end)", ".slice(start, end)", ".subString(start, end)", ".part(start, end)"],
                "answer": 0,
                "difficulty": "easy",
            },
            {
                "q": 'What does "Hello".toUpperCase() return?',
                "options": ["HELLO", "hello", "Hello", "Error"],
                "answer": 0,
                "difficulty": "medium",
            },
            {
                "q": "Which method splits a string into an array using a delimiter?",
                "options": [".split(delimiter)", ".divide(delimiter)", ".parts(delimiter)", ".tokenize(delimiter)"],
                "answer": 0,
                "difficulty": "medium",
            },
            {
                "q": "Why is String immutable in Java?",
                "options": [
                    "For security, thread-safety, and caching benefits (the string pool)",
                    "Because Java doesn't support string modification at all",
                    "To save keywords in the compiler",
                    "It's actually mutable",
                ],
                "answer": 0,
                "difficulty": "hard",
            },
            {
                "q": 'What does "Java".equals("java") return, and why?',
                "options": [
                    "false, because String comparison is case-sensitive",
                    "true, because Java ignores case by default",
                    "true, because == is used internally",
                    "A compile error",
                ],
                "answer": 0,
                "difficulty": "hard",
            },
        ],
    },
]

DIFFICULTY_ORDER = ["easy", "medium", "hard"]
DIFFICULTY_UNLOCK_STREAK = {"easy": 0, "medium": 3, "hard": 7}


def unlocked_difficulties(streak: int) -> list:
    return [d for d in DIFFICULTY_ORDER if streak >= DIFFICULTY_UNLOCK_STREAK[d]]


def next_locked_tier(streak: int):
    for d in DIFFICULTY_ORDER:
        if streak < DIFFICULTY_UNLOCK_STREAK[d]:
            return d, DIFFICULTY_UNLOCK_STREAK[d]
    return None

FLASHCARDS = [
    {"term": "JVM", "def": "Java Virtual Machine — runs compiled bytecode on any platform."},
    {"term": "JDK", "def": "Java Development Kit — the tools to write and compile Java programs."},
    {"term": "Bytecode", "def": "Platform-independent code Java compiles to before it runs."},
    {"term": "Class", "def": "A blueprint for creating objects."},
    {"term": "Object", "def": "An instance of a class."},
    {"term": "Encapsulation", "def": "Bundling data and methods, restricting direct access to some of it."},
    {"term": "Inheritance", "def": "A class acquiring the properties and behavior of another class."},
    {"term": "Polymorphism", "def": "An object's ability to take many forms, via overriding or overloading."},
    {"term": "Interface", "def": "A contract of methods a class agrees to implement."},
    {"term": "Static", "def": "Belongs to the class itself, not to any one instance."},
    {"term": "Exception", "def": "An event that disrupts normal flow, handled with try/catch."},
    {"term": "ArrayList", "def": "A resizable array implementation of the List interface."},
    {"term": "NullPointerException", "def": "Thrown when you call a method or access a field on a null reference."},
    {"term": "Checked exception", "def": "An exception the compiler forces you to catch or declare with throws."},
    {"term": "String pool", "def": "A cache of reused String literals that helps Java save memory."},
    {"term": "Immutable", "def": "Once created, the object's state can never change (like String)."},
]

CHALLENGES = [
    {
        "code": 'int x = 5;\nx += 3;\nSystem.out.println(x);',
        "options": ["8", "5", "3", "Compile error"],
        "answer": 0,
        "difficulty": "easy",
    },
    {
        "code": 'String s = "Java";\nSystem.out.println(s.length());',
        "options": ["4", "5", "3", "Compile error"],
        "answer": 0,
        "difficulty": "easy",
    },
    {
        "code": 'for (int i = 0; i < 3; i++) {\n  System.out.print(i);\n}',
        "options": ["012", "123", "0123", "3"],
        "answer": 0,
        "difficulty": "easy",
    },
    {
        "code": 'int a = 7;\nint b = 2;\nSystem.out.println(a / b);',
        "options": ["3", "3.5", "4", "Compile error"],
        "answer": 0,
        "difficulty": "easy",
    },
    {
        "code": 'boolean flag = false;\nif (!flag) {\n  System.out.println("Brewing");\n} else {\n  System.out.println("Idle");\n}',
        "options": ["Brewing", "Idle", "Compile error", "Nothing prints"],
        "answer": 0,
        "difficulty": "easy",
    },
    {
        "code": (
            'class Cup { int size = 8; }\n'
            'class BigCup extends Cup { int size = 16; }\n\n'
            'BigCup c = new BigCup();\n'
            'System.out.println(c.size);'
        ),
        "options": ["16", "8", "Compile error", "0"],
        "answer": 0,
        "difficulty": "easy",
    },
    {
        "code": 'String s = null;\ns.length();\n// what happens when this line runs?',
        "options": [
            "Throws a NullPointerException at runtime",
            "Prints 0",
            "Prints null",
            "Compile error",
        ],
        "answer": 0,
        "difficulty": "medium",
    },
    {
        "code": 'int[] arr = {1, 2, 3};\nSystem.out.println(arr[3]);',
        "options": [
            "Throws an ArrayIndexOutOfBoundsException",
            "Prints 0",
            "Prints null",
            "Compile error",
        ],
        "answer": 0,
        "difficulty": "hard",
    },
]

DEFAULT_PROGRESS = {
    "xp": 0,
    "streak": 0,
    "longest_streak": 0,
    "last_practice_date": None,
    "history": [],
    "units_done": {},
    "flashcards_seen": 0,
    "challenges_done": 0,
}


# ---------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------

def load_progress() -> dict:
    if STORAGE_PATH.exists():
        try:
            data = json.loads(STORAGE_PATH.read_text())
            merged = dict(DEFAULT_PROGRESS)
            merged.update(data)
            return merged
        except (json.JSONDecodeError, OSError):
            pass
    return dict(DEFAULT_PROGRESS)


def save_progress(progress: dict) -> None:
    try:
        STORAGE_PATH.write_text(json.dumps(progress, indent=2))
    except OSError as e:
        console.print(f"[red]Could not save progress: {e}[/red]")


# ---------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------

def today_str() -> str:
    return date.today().isoformat()


def days_ago_str(n: int) -> str:
    return (date.today() - timedelta(days=n)).isoformat()


def level_from_xp(xp: int) -> int:
    return xp // LEVEL_STEP + 1


def xp_into_level(xp: int) -> int:
    return xp % LEVEL_STEP


def mark_practiced_today(progress: dict, xp_gain: int, extra: dict | None = None) -> str:
    """Update streak/XP after a completed session. Returns a status message."""
    today = today_str()
    yesterday = days_ago_str(1)
    message = ""

    if progress["last_practice_date"] != today:
        if progress["last_practice_date"] == yesterday:
            progress["streak"] += 1
        else:
            progress["streak"] = 1
        progress["longest_streak"] = max(progress["longest_streak"], progress["streak"])
        progress["last_practice_date"] = today
        if today not in progress["history"]:
            progress["history"].append(today)
        message = (
            f"Streak day {progress['streak']}! \u2615"
            if progress["streak"] > 1
            else "Streak started! \u2615"
        )

    progress["xp"] += xp_gain
    if extra:
        progress.update(extra)
    save_progress(progress)
    return message


MUG_FRAMES = {
    0: [
        "     ",
        "  ___",
        " |   |__",
        " |      |",
        " |______|",
    ],
    1: [
        " ( (",
        "  ___",
        " |   |__",
        " |~~~~~ |",
        " |______|",
    ],
    2: [
        " ( (  ) )",
        "  ___",
        " |   |__",
        " |~~~~~ |",
        " |______|",
    ],
}


def render_mug(streak: int, done_today: bool) -> Text:
    wisps = 0 if streak == 0 else min(2, (streak // 3) + 1)
    lines = MUG_FRAMES[wisps]
    fill_color = TEAL if done_today else RED
    text = Text()
    for i, line in enumerate(lines):
        style = GOLD if i == 0 else (fill_color if "~" in line else CREAM)
        text.append(line + "\n", style=style)
    return text


# ---------------------------------------------------------------
# Screens
# ---------------------------------------------------------------

def show_header(progress: dict) -> None:
    done_today = progress["last_practice_date"] == today_str()
    mug = render_mug(progress["streak"], done_today)

    stats = Table.grid(padding=(0, 2))
    stats.add_column(justify="left")
    stats.add_row(f"[bold {RED}]\u2b24 Streak[/bold {RED}]  [bold]{progress['streak']}[/bold] days")
    stats.add_row(f"[bold {GOLD}]\u2b24 XP[/bold {GOLD}]      [bold]{progress['xp']}[/bold]")
    stats.add_row(f"[bold {TEAL}]\u2b24 Level[/bold {TEAL}]   [bold]{level_from_xp(progress['xp'])}[/bold]")

    body = Table.grid(padding=(0, 3))
    body.add_column()
    body.add_column()
    body.add_row(Align(mug), stats)

    console.print(
        Panel(
            body,
            title="[bold]LearnJava[/bold]",
            subtitle="daily brew",
            border_style=RED,
            box=box.ROUNDED,
        )
    )


def home_menu(progress: dict) -> str:
    console.clear()
    show_header(progress)

    done_today = progress["last_practice_date"] == today_str()
    goal_text = (
        "[green]Today's brew is done \u2014 come back tomorrow.[/green]"
        if done_today
        else "[yellow]Finish a unit, deck, or code set to keep your streak.[/yellow]"
    )
    console.print(Panel(goal_text, border_style=GOLD, box=box.ROUNDED))

    unlocked = unlocked_difficulties(progress["streak"])
    locked = next_locked_tier(progress["streak"])
    tier_text = f"[bold {TEAL}]Unlocked:[/bold {TEAL}] " + " + ".join(d.capitalize() for d in unlocked)
    if locked:
        tier_name, tier_streak = locked
        tier_text += f"   [dim]({tier_name.capitalize()} unlocks at a {tier_streak}-day streak)[/dim]"
    console.print(tier_text + "\n")

    table = Table(box=box.SIMPLE, show_header=True, header_style=f"bold {GOLD}")
    table.add_column("#")
    table.add_column("Unit")
    table.add_column("Best score")
    for idx, unit in enumerate(UNITS, start=1):
        available = [q for q in unit["questions"] if q["difficulty"] in unlocked]
        best = progress["units_done"].get(unit["id"], 0)
        table.add_row(str(idx), f"{unit['title']}\n[dim]{unit['blurb']}[/dim]", f"{best}/{len(available)}")
    console.print(table)

    console.print(
        f"\n[bold]{len(UNITS) + 1}[/bold] Flashcards   "
        f"[bold]{len(UNITS) + 2}[/bold] Code challenges   "
        f"[bold]{len(UNITS) + 3}[/bold] Progress   "
        f"[bold]0[/bold] Exit\n"
    )

    choices = [str(i) for i in range(len(UNITS) + 4)]
    return Prompt.ask("Choose an option", choices=choices, show_choices=False)


DIFFICULTY_XP_MULTIPLIER = {"easy": 1, "medium": 1.5, "hard": 2}


def run_quiz(unit: dict, progress: dict) -> None:
    console.clear()
    console.print(Panel(f"[bold]{unit['title']}[/bold]", border_style=RED, box=box.ROUNDED))

    unlocked = unlocked_difficulties(progress["streak"])
    questions = [q for q in unit["questions"] if q["difficulty"] in unlocked]

    correct = 0
    xp_gain = 0
    letters = ["A", "B", "C", "D"]
    diff_style = {"easy": TEAL, "medium": GOLD, "hard": RED}

    for i, q in enumerate(questions, start=1):
        d = q["difficulty"]
        console.print(f"\n[bold]Q{i}. {q['q']}[/bold]  [{diff_style[d]}]({d})[/{diff_style[d]}]")
        for letter, opt in zip(letters, q["options"]):
            console.print(f"  [{GOLD}]{letter}[/{GOLD}]. {opt}")
        choice = Prompt.ask("Your answer", choices=letters[: len(q["options"])], show_choices=False).upper()
        picked = letters.index(choice)
        if picked == q["answer"]:
            console.print(f"[bold {TEAL}]Correct![/bold {TEAL}]")
            correct += 1
            xp_gain += int(XP_PER_QUIZ_CORRECT * DIFFICULTY_XP_MULTIPLIER[d])
        else:
            console.print(f"[bold {RED}]Not quite.[/bold {RED}] Correct answer: {q['options'][q['answer']]}")

    best = max(progress["units_done"].get(unit["id"], 0), correct)
    msg = mark_practiced_today(progress, xp_gain, {"units_done": {**progress["units_done"], unit["id"]: best}})

    console.print(
        Panel(
            f"You got {correct}/{len(questions)} right.\n"
            f"[{GOLD}]+{xp_gain} XP[/{GOLD}]" + (f"\n{msg}" if msg else ""),
            title="Unit complete",
            border_style=TEAL,
            box=box.ROUNDED,
        )
    )
    Prompt.ask("[dim]Press Enter to continue[/dim]", default="", show_default=False)


def run_flashcards(progress: dict) -> None:
    console.clear()
    console.print(Panel("[bold]Flashcards[/bold]", border_style=GOLD, box=box.ROUNDED))
    seen = 0
    i = 0
    total = len(FLASHCARDS)

    while i < total:
        card = FLASHCARDS[i]
        console.print(f"\n[dim]Card {i + 1} of {total}[/dim]")
        console.print(Panel(f"[bold]{card['term']}[/bold]", border_style=RED, box=box.ROUNDED))
        action = Prompt.ask(
            "[Enter] flip   [n] next   [p] prev   [q] finish deck",
            default="",
            show_default=False,
        ).lower()

        if action == "":
            console.print(Panel(card["def"], border_style=TEAL, box=box.ROUNDED))
            seen += 1
            Prompt.ask("[dim]Press Enter to continue[/dim]", default="", show_default=False)
            i += 1
        elif action == "n":
            i += 1
        elif action == "p":
            i = max(0, i - 1)
        elif action == "q":
            break

    xp_gain = max(seen, 1) * XP_PER_FLASHCARD
    msg = mark_practiced_today(progress, xp_gain, {"flashcards_seen": progress["flashcards_seen"] + seen})
    console.print(
        Panel(
            f"Reviewed {seen} card(s).\n[{GOLD}]+{xp_gain} XP[/{GOLD}]" + (f"\n{msg}" if msg else ""),
            title="Deck session complete",
            border_style=TEAL,
            box=box.ROUNDED,
        )
    )
    Prompt.ask("[dim]Press Enter to continue[/dim]", default="", show_default=False)


def run_challenges(progress: dict) -> None:
    console.clear()
    console.print(Panel("[bold]Predict the output[/bold]", border_style=RED, box=box.ROUNDED))

    unlocked = unlocked_difficulties(progress["streak"])
    challenges = [c for c in CHALLENGES if c["difficulty"] in unlocked]

    correct = 0
    xp_gain = 0
    letters = ["A", "B", "C", "D"]
    diff_style = {"easy": TEAL, "medium": GOLD, "hard": RED}

    for i, c in enumerate(challenges, start=1):
        d = c["difficulty"]
        console.print(f"\n[dim]Snippet {i} of {len(challenges)}[/dim]  [{diff_style[d]}]({d})[/{diff_style[d]}]")
        console.print(Syntax(c["code"], "java", theme="monokai", line_numbers=False))
        for letter, opt in zip(letters, c["options"]):
            console.print(f"  [{GOLD}]{letter}[/{GOLD}]. {opt}")
        choice = Prompt.ask("Predicted output", choices=letters[: len(c["options"])], show_choices=False).upper()
        picked = letters.index(choice)
        if picked == c["answer"]:
            console.print(f"[bold {TEAL}]Correct![/bold {TEAL}]")
            correct += 1
            xp_gain += int(XP_PER_CHALLENGE * DIFFICULTY_XP_MULTIPLIER[d])
        else:
            console.print(f"[bold {RED}]Not quite.[/bold {RED}] Correct answer: {c['options'][c['answer']]}")

    msg = mark_practiced_today(progress, xp_gain, {"challenges_done": progress["challenges_done"] + correct})
    console.print(
        Panel(
            f"You predicted {correct}/{len(challenges)} outputs correctly.\n"
            f"[{GOLD}]+{xp_gain} XP[/{GOLD}]" + (f"\n{msg}" if msg else ""),
            title="Code set complete",
            border_style=TEAL,
            box=box.ROUNDED,
        )
    )
    Prompt.ask("[dim]Press Enter to continue[/dim]", default="", show_default=False)


def show_progress(progress: dict) -> None:
    console.clear()
    console.print(Panel("[bold]Progress[/bold]", border_style=TEAL, box=box.ROUNDED))

    table = Table(box=box.SIMPLE)
    table.add_column("Metric")
    table.add_column("Value", justify="right")
    table.add_row("Current streak", f"{progress['streak']} days")
    table.add_row("Longest streak", f"{progress['longest_streak']} days")
    table.add_row("Total XP", str(progress["xp"]))
    table.add_row("Level", str(level_from_xp(progress["xp"])))
    table.add_row("Flashcards reviewed", str(progress["flashcards_seen"]))
    table.add_row("Code challenges solved", str(progress["challenges_done"]))
    console.print(table)

    console.print("\n[bold]Last 14 days[/bold]")
    days = [days_ago_str(n) for n in range(13, -1, -1)]
    calendar_line = Text()
    for d in days:
        if d in progress["history"]:
            calendar_line.append("\u2588\u2588 ", style=RED)
        else:
            calendar_line.append("\u2591\u2591 ", style="dim")
    console.print(calendar_line)

    console.print("\n[bold]Level progress[/bold]")
    into_level = xp_into_level(progress["xp"])
    filled = int((into_level / LEVEL_STEP) * 30)
    bar = "\u2588" * filled + "\u2591" * (30 - filled)
    console.print(f"[{TEAL}]{bar}[/{TEAL}]  {into_level}/{LEVEL_STEP} XP to level {level_from_xp(progress['xp']) + 1}")

    Prompt.ask("\n[dim]Press Enter to continue[/dim]", default="", show_default=False)


# ---------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------

def main() -> None:
    progress = load_progress()

    while True:
        choice = home_menu(progress)
        idx = int(choice)

        if idx == 0:
            console.print("\n[dim]See you tomorrow for the next brew. \u2615[/dim]")
            sys.exit(0)
        elif 1 <= idx <= len(UNITS):
            run_quiz(UNITS[idx - 1], progress)
        elif idx == len(UNITS) + 1:
            run_flashcards(progress)
        elif idx == len(UNITS) + 2:
            run_challenges(progress)
        elif idx == len(UNITS) + 3:
            show_progress(progress)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[dim]Interrupted. Progress up to your last completed session is saved.[/dim]")
        sys.exit(0)
