# Loop Lab

A small full-stack project that teaches Python `for` loops and loop variables.
Pick a lesson, change the inputs, and scrub through each iteration to watch
the loop variable change. The backend runs real Python loops (no `exec`/`eval`).

## Run it

    pip install -r requirements.txt
    python app.py          # http://127.0.0.1:5000
    pytest                 # 13 tests

## Python fundamentals demonstrated

| Concept | Where |
| --- | --- |
| `for` over `range(start, stop, step)`, negative steps, empty loops | `range_demo` |
| `enumerate`, `zip`, tuple unpacking | `enumerate_demo`, `zip_demo` |
| Nested loops | `nested_demo` |
| `break`, `continue`, `for ... else` | `break_continue_demo`, `for_else_demo` |
| Loop variable persists after the loop | `after` in every demo |
| Late binding of loop variables in closures | `closures_demo` |
| Accumulator pattern, dict `.items()` | `accumulator_demo`, `dict_demo` |
| Functions, dicts, lists, f-strings, exceptions, custom error class | `loops.py` |
| Input validation and size limits | `_int`, `_items`, `MAX_STEPS` |

## API

- `GET  /api/demos` : lesson list with code and input fields
- `POST /api/run/<id>` : run a lesson with a JSON body of params
- `GET  /api/history` : last 10 runs (in memory)

## Structure

    app.py            Flask routes
    loops.py          the lessons (pure functions) and registry
    static/           HTML, CSS, vanilla JS frontend
    tests/            pytest suite for the API
