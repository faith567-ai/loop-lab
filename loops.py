"""Loop Lab demos: every lesson is a plain Python function (no exec/eval).

Each demo takes a dict of user params and returns:
  steps  -> one entry per loop iteration: {"vars": {...}, "note": str, "status": "ok|skip|stop"}
  after  -> variables as they exist once the loop has finished
  lesson -> the one-sentence takeaway
"""

MAX_STEPS = 200


class DemoError(ValueError):
    """Bad user input. The API turns this into a 400 response."""


# ---------- input helpers ----------
def _int(params, key, default, lo=-1000, hi=1000):
    raw = params.get(key, default)
    try:
        value = int(raw)
    except (TypeError, ValueError):
        raise DemoError(f"{key} must be a whole number")
    if not lo <= value <= hi:
        raise DemoError(f"{key} must be between {lo} and {hi}")
    return value


def _items(params, key, default, limit=30):
    raw = params.get(key, default)
    items = [part.strip() for part in str(raw).split(",") if part.strip()]
    if not items:
        raise DemoError(f"{key} needs at least one value, separated by commas")
    if len(items) > limit:
        raise DemoError(f"{key} can hold at most {limit} values")
    return items


def _step(vars_, note, status="ok"):
    return {"vars": vars_, "note": note, "status": status}


# ---------- demos ----------
def range_demo(p):
    start = _int(p, "start", 0)
    stop = _int(p, "stop", 10)
    step = _int(p, "step", 1)
    if step == 0:
        raise DemoError("step cannot be 0")
    steps = []
    for i in range(start, stop, step):
        steps.append(_step({"i": i}, f"i is {i}"))
        if len(steps) > MAX_STEPS:
            raise DemoError(f"that is more than {MAX_STEPS} iterations; narrow the range")
    after = {"i": steps[-1]["vars"]["i"]} if steps else {"i": "never assigned"}
    return {
        "steps": steps,
        "after": after,
        "lesson": "range(start, stop, step) stops before stop, and i keeps its last value after the loop.",
    }


def enumerate_demo(p):
    items = _items(p, "items", "red, green, blue")
    start = _int(p, "start", 1)
    steps = []
    for index, item in enumerate(items, start):
        steps.append(_step({"index": index, "item": item}, f"item #{index} is {item}"))
    return {
        "steps": steps,
        "after": {"index": index, "item": item},
        "lesson": "enumerate hands you a counter and the item together, so you never manage the counter yourself.",
    }


def zip_demo(p):
    letters = _items(p, "letters", "a, b, c")
    numbers = _items(p, "numbers", "1, 2, 3, 4")
    steps = []
    for letter, number in zip(letters, numbers):
        steps.append(_step({"letter": letter, "number": number}, f"{letter} pairs with {number}"))
    dropped = abs(len(letters) - len(numbers))
    return {
        "steps": steps,
        "after": {"pairs": len(steps), "left unpaired": dropped},
        "lesson": "zip walks two lists in step and stops at the shorter one; extras are silently dropped.",
    }


def nested_demo(p):
    rows = _int(p, "rows", 3, 1, 12)
    cols = _int(p, "cols", 4, 1, 12)
    steps = []
    for r in range(1, rows + 1):
        for c in range(1, cols + 1):
            steps.append(_step({"r": r, "c": c, "product": r * c}, f"{r} x {c} = {r * c}"))
    return {
        "steps": steps,
        "after": {"r": r, "c": c, "iterations": rows * cols},
        "lesson": "The inner loop finishes completely for every single step of the outer loop.",
    }


def break_continue_demo(p):
    limit = _int(p, "limit", 12, 1, 50)
    skip = _int(p, "skip_multiple_of", 3, 1, 10)
    stop_at = _int(p, "stop_at", 10, 1, 50)
    steps = []
    for n in range(1, limit + 1):
        if n % skip == 0:
            steps.append(_step({"n": n}, f"continue: {n} is a multiple of {skip}", "skip"))
            continue
        if n == stop_at:
            steps.append(_step({"n": n}, f"break: reached {stop_at}", "stop"))
            break
        steps.append(_step({"n": n}, f"n is {n}"))
    return {
        "steps": steps,
        "after": {"n": n},
        "lesson": "continue jumps to the next iteration; break leaves the loop entirely.",
    }


def for_else_demo(p):
    values = _items(p, "values", "4, 8, 15, 16, 23, 42")
    target = str(p.get("target", "15")).strip()
    steps = []
    result = None
    for index, value in enumerate(values):
        hit = value == target
        steps.append(
            _step({"index": index, "value": value}, "match, break" if hit else "no match", "stop" if hit else "ok")
        )
        if hit:
            result = f"found at index {index}"
            break
    else:
        result = "not found (the else block ran because nothing triggered break)"
    return {
        "steps": steps,
        "after": {"result": result},
        "lesson": "A for loop's else block runs only if the loop finished without hitting break.",
    }


def closures_demo(p):
    n = _int(p, "n", 3, 1, 10)
    broken, fixed = [], []
    for i in range(n):
        broken.append(lambda: i)        # looks up i later, when called
        fixed.append(lambda i=i: i)     # captures i's value right now
    steps = []
    for k in range(n):
        steps.append(
            _step({"k": k, "broken()": broken[k](), "fixed()": fixed[k]()}, f"function #{k} returns {broken[k]()} vs {fixed[k]()}")
        )
    return {
        "steps": steps,
        "after": {"i": i},
        "lesson": "A loop variable is one shared name, not a new variable per pass. Lambdas read it late; default arguments freeze it.",
    }


def dict_demo(p):
    inventory = {}
    for pair in _items(p, "pairs", "apple:3, pear:5, plum:2"):
        name, _, qty = pair.partition(":")
        try:
            inventory[name.strip()] = int(qty)
        except ValueError:
            raise DemoError(f'"{pair}" should look like name:number')
    steps = []
    total = 0
    for key, value in inventory.items():
        total += value
        steps.append(_step({"key": key, "value": value, "total": total}, f"added {value} for {key}"))
    return {
        "steps": steps,
        "after": {"total": total},
        "lesson": "Loop over .items() to unpack each key and value in one line.",
    }


def accumulator_demo(p):
    n = _int(p, "n", 5, 1, 20)
    total, product = 0, 1
    steps = []
    for i in range(1, n + 1):
        total += i
        product *= i
        steps.append(_step({"i": i, "total": total, "product": product}, f"total {total}, product {product}"))
    return {
        "steps": steps,
        "after": {"total": total, "product (n!)": product},
        "lesson": "Set an accumulator before the loop, update it inside, read it after.",
    }


def _field(name, label, default, kind="number"):
    return {"name": name, "label": label, "default": default, "type": kind}


DEMOS = {
    "range": {
        "title": "range()",
        "summary": "Count with a start, a stop, and a step.",
        "code": "for i in range(start, stop, step):\n    print(i)",
        "fields": [_field("start", "start", 0), _field("stop", "stop", 10), _field("step", "step", 1)],
        "run": range_demo,
    },
    "enumerate": {
        "title": "enumerate()",
        "summary": "Get the position and the item together.",
        "code": "for index, item in enumerate(items, start):\n    print(index, item)",
        "fields": [_field("items", "items", "red, green, blue", "text"), _field("start", "start", 1)],
        "run": enumerate_demo,
    },
    "zip": {
        "title": "zip()",
        "summary": "Loop over two lists at once.",
        "code": "for letter, number in zip(letters, numbers):\n    print(letter, number)",
        "fields": [_field("letters", "letters", "a, b, c", "text"), _field("numbers", "numbers", "1, 2, 3, 4", "text")],
        "run": zip_demo,
    },
    "nested": {
        "title": "Nested loops",
        "summary": "A loop inside a loop builds a table.",
        "code": "for r in range(1, rows + 1):\n    for c in range(1, cols + 1):\n        print(r * c)",
        "fields": [_field("rows", "rows", 3), _field("cols", "columns", 4)],
        "run": nested_demo,
    },
    "break_continue": {
        "title": "break and continue",
        "summary": "Skip an iteration or leave the loop early.",
        "code": "for n in range(1, limit + 1):\n    if n % skip == 0:\n        continue\n    if n == stop_at:\n        break\n    print(n)",
        "fields": [_field("limit", "limit", 12), _field("skip_multiple_of", "skip multiples of", 3), _field("stop_at", "stop at", 10)],
        "run": break_continue_demo,
    },
    "for_else": {
        "title": "for ... else",
        "summary": "Run code only when the loop was not broken.",
        "code": "for index, value in enumerate(values):\n    if value == target:\n        result = 'found'\n        break\nelse:\n    result = 'not found'",
        "fields": [_field("values", "values", "4, 8, 15, 16, 23, 42", "text"), _field("target", "look for", "15", "text")],
        "run": for_else_demo,
    },
    "accumulator": {
        "title": "Accumulators",
        "summary": "Build a running total and a factorial.",
        "code": "total, product = 0, 1\nfor i in range(1, n + 1):\n    total += i\n    product *= i",
        "fields": [_field("n", "n", 5)],
        "run": accumulator_demo,
    },
    "dict": {
        "title": "Dictionaries",
        "summary": "Unpack keys and values with .items().",
        "code": "total = 0\nfor key, value in inventory.items():\n    total += value",
        "fields": [_field("pairs", "name:number pairs", "apple:3, pear:5, plum:2", "text")],
        "run": dict_demo,
    },
    "closures": {
        "title": "Loop variable gotcha",
        "summary": "Why lambdas made in a loop all return the same value.",
        "code": "for i in range(n):\n    broken.append(lambda: i)\n    fixed.append(lambda i=i: i)",
        "fields": [_field("n", "functions to make", 3)],
        "run": closures_demo,
    },
}
