"""Check that a theme.json has exactly the shape the Remotion engine reads.

Usage: python3 check_theme.py styles/<style-name>/theme.json
Prints OK, or every problem it finds, and ends with exit code 1 if there are any.
"""
import json, re, sys

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
SHAPE = {
    "name": str,
    "colors": {"background": "hex", "text": "hex", "accent": "hex", "punch": "hex"},
    "fonts": {"headline": str, "body": str},
    "headline": {"size": int, "case": ("upper", "title", "sentence"), "weight": int},
    "captions": {"position": ("bottom-strip", "center"), "wordsPerCaption": int, "case": str,
                 "highlightColor": "hex", "box": bool},
    "pacing": {"cutsPer10s": "number", "wordsPerSecond": "number"},
    "faceWindow": {"width": int, "height": int, "radius": int},
    "notes": str,
}


def check(value, rule, where, problems):
    if isinstance(rule, dict):
        if not isinstance(value, dict):
            problems.append(f"{where}: should be an object")
            return
        for k in value:
            if k not in rule:
                problems.append(f"{where}.{k}: not part of the shape, remove it")
        for k, r in rule.items():
            if k not in value:
                problems.append(f"{where}.{k}: missing")
            else:
                check(value[k], r, f"{where}.{k}", problems)
    elif rule == "hex":
        if not (isinstance(value, str) and HEX.match(value)):
            problems.append(f"{where}: should be a colour like #1a2b3c, got {value!r}")
    elif rule == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            problems.append(f"{where}: should be a number, got {value!r}")
    elif isinstance(rule, tuple):
        if value not in rule:
            problems.append(f"{where}: should be one of {', '.join(rule)}, got {value!r}")
    elif rule is int:
        if isinstance(value, bool) or not isinstance(value, int):
            problems.append(f"{where}: should be a whole number, got {value!r}")
    elif not isinstance(value, rule) or (rule is str and not value.strip()):
        problems.append(f"{where}: should be {'text' if rule is str else 'true or false'}, got {value!r}")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        with open(sys.argv[1]) as f:
            data = json.load(f)
    except Exception as e:
        print(f"Not valid JSON: {e}")
        sys.exit(1)
    problems = []
    check(data, SHAPE, "theme", problems)
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print("OK: theme.json has the exact shape.")


if __name__ == "__main__":
    main()
