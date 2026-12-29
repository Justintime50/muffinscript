# CHANGELOG

## v0.3.0 (2026-12-28)

- Supports Python 3.11 and newer instead of only Python 3.15
- Fixes `if` running its body when the condition is `false` or `null`
- Fixes `for` loops over list literals, as shown in the README
- Fixes `float()` failing on quoted strings, and evaluates `str()`, `int()` and `float()` at runtime so they work on variables
- Fixes `int()` crashing on numeric arguments
- Fixes `str(false)` and `str(null)` returning `False` and `None`
- Fixes `type()` treating string literals as variables and reporting `str` for booleans and `null`
- Fixes strings ending at the other quote character, so `"it's"` works
- Fixes comparing string literals, and comparing a variable holding `null` or a boolean with `null` or a boolean literal
- Fixes division by zero and invalid operand types printing a Python traceback
- Fixes the `muffin` command missing after a pip install, and the installed command crashing when started without a file
- Fixes the "Foor loops" typo in the README
- Excludes tests from built wheels
- Migrates license metadata to an SPDX expression
- Adds the missing `py.typed` marker
- Bumps development dependencies and the Codecov GitHub Action

## v0.2.0 (2026-01-11)

- Upgraded Python to 3.14 under the hood

## v0.1.0 (2025-08-25)

- Data types: `str` (either `"` or `'` work), `int`, `float`, `bool`, `list`, `null`
- Arithmetic: `+`, `-`, `*`, `/`, `%`
- Comparison operators: `==`, `!=`, `>`, `>=`, `<`, `<=`
- Variable assignment: `foo = "hello world"`
- String interpolation: `foo = "hello #{bar}"`
- Type coercion: `str(2)`, `int("2")`, `float("2.5")`
- If statements: `if (foo == bar) { ... }`
  - Else statements: `if (...) { ... } else { ... }`
- Foor loops: `for (item in myList) { ... }`
  - Lists: `[1, 2, 3]`
- Comments (inline and standalone): `// This is a comment`
- Clear, colored error messages: `ERROR - Invalid expression | line: 3`
- REPL: Use `muffin` to enter
- Standard library
  - Print to console: `p("hello world")`
  - Type checking: `type("hello world")`
  - String concatenation: `cat("hello ", foo)`
  - Sleep: `sleep(10.5)`
- Debug mode by passing `MUFFIN_DEBUG=true`
