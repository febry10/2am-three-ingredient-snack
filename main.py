#!/usr/bin/env python3
"""2 AM Carbonara Ramen — a three-ingredient midnight snack recipe.

Instant ramen is the food of 2 AM, but plain ramen is a little sad.
One beaten egg and a handful of Parmesan, stirred in off the heat,
turn it into something silky and salty like carbonara — five minutes,
one pot, eaten standing up in the kitchen.

Writes the recipe text to /output/entry.txt (plus
$MAKEFUN_OUTPUT_DIR/entry.txt when that variable is set), after
checking it against the 1-600 character gate.
Standard library only; no network.
"""

import os
import sys

RECIPE = (
    "2 AM Carbonara Ramen\n"
    "\n"
    "Ingredients: 1 pack instant noodles, 1 egg, a handful of grated Parmesan.\n"
    "\n"
    "1. Cook the noodles, drain almost all the water.\n"
    "2. Off the heat, stir in the beaten egg and Parmesan until creamy.\n"
    "3. Eat straight from the pot, standing up in the kitchen.\n"
    "\n"
    "Instant ramen, but make it carbonara \u2014 salty, silky, and gone in five minutes."
)
GATE_MAX = 600


def validate(text):
    """Return an error string if text breaks the gate, else None."""
    if not text.strip():
        return "recipe is only white space"
    if len(text) > GATE_MAX:
        return f"recipe is {len(text)} chars, over the {GATE_MAX} gate"
    # The brief is exactly three ingredients, named in the Ingredients line:
    # "a, b, c." — two commas in the ingredient list, no more.
    ingredients = text.split("Ingredients:", 1)[1].split(".", 1)[0]
    if ingredients.count(",") != 2:
        return "recipe must name exactly three ingredients"
    # The steps must be numbered 1, 2, 3 in order — a recipe whose steps
    # are out of order or unnumbered is not followable half-asleep.
    steps = [
        line
        for line in text.split("\n")
        if line[:2] in ("1.", "2.", "3.") and line[2:3] == " "
    ]
    if [s[0] for s in steps] != ["1", "2", "3"]:
        return "recipe steps must be numbered 1, 2, 3 in order"
    # No step may be an empty number: every step line must carry an
    # instruction after "N. " — a bare number is unreadable.
    if any(not step[3:].strip() for step in steps):
        return "recipe step must have text after its number"
    text.encode("utf-8")  # raises if not encodable
    return None


def write_to(directory, text):
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "entry.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text + "\n")
    with open(path, encoding="utf-8") as handle:
        if handle.read().rstrip("\n") != text:
            raise OSError(f"read-back mismatch at {path}")
    return path


def main():
    problem = validate(RECIPE)
    if problem:
        raise SystemExit(problem)

    targets = ["/output"]
    extra = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if extra and extra not in targets:
        targets.append(extra)

    done = []
    for directory in targets:
        try:
            done.append(write_to(directory, RECIPE))
        except OSError as exc:
            if directory == "/output" and extra:
                continue  # local run: the env dir is the real target
            raise SystemExit(f"cannot write to {directory}: {exc}") from exc

    if not done:
        raise SystemExit("no output directory was writable")
    print(f"wrote {', '.join(done)} ({len(RECIPE)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
