claude --resume 105ab431-3ab7-4c31-9ba5-f9532779f0fd
# Plan: Add Tree-sitter Syntax Highlighting

## Context
The mini editor currently renders text with no syntax highlighting — `editor_update_row()` only does tab expansion, and `editor_draw_rows()` dumps each line as a plain string. We want to add Python syntax highlighting using tree-sitter, which parses the full file and gives precise node-type information for tokens.

---

## Step 1: Git branch & dependencies

```bash
git checkout -b expr/tree-sitter
uv add tree-sitter tree-sitter-python
```

---

## Step 2: Extend `EditorRow` — `src/mini/types.py`

Add `hl: list[int]` to `EditorRow`. This is a per-character highlight array **in render space** (aligned with `row.render`, length == `row.render_size`). Empty list means "no highlighting".

```python
@dataclass
class EditorRow:
    size: int
    chars: str
    render_size: int
    render: str
    hl: list[int] = field(default_factory=list)  # add this
```

(Import `field` from `dataclasses`.)

---

## Step 3: Create `src/mini/highlight.py`

New module — owns all tree-sitter logic, no circular imports since it only imports from `types.py` and `config.py`.

### Highlight types (int constants)
```
HL_NORMAL = 0
HL_COMMENT = 1
HL_KEYWORD = 2
HL_STRING = 3
HL_NUMBER = 4
HL_FUNCTION = 5   # def foo(...) — the name
HL_TYPE = 6       # class Foo — the name
```

### Color map (ANSI SGR codes)
```
HL_NORMAL   → "\x1b[39m"   default fg
HL_COMMENT  → "\x1b[90m"   dark gray
HL_KEYWORD  → "\x1b[33m"   yellow
HL_STRING   → "\x1b[32m"   green
HL_NUMBER   → "\x1b[36m"   cyan
HL_FUNCTION → "\x1b[94m"   bright blue
HL_TYPE     → "\x1b[35m"   magenta
```

### Module-level initialisation
```python
import tree_sitter_python as tspython
from tree_sitter import Language, Parser

_LANG = Language(tspython.language())
_PARSER = Parser(_LANG)
```

### `_cx_to_rx(row, cx)` helper
Inline copy of `editor_row_cx_to_rx` (avoids circular import from `editor.py`) — converts a chars-space column to render-space column, accounting for tab expansion.

### Tree-sitter query
```scheme
(comment) @comment
(string) @string
(integer) @number
(float) @number
(function_definition name: (identifier) @function)
(class_definition name: (identifier) @type)
(identifier) @identifier   ; for keyword matching
```

### `update_syntax(E: EditorConfig)`
1. Return early if `E.file_name` doesn't end with `.py` — clear all `row.hl` and return.
2. Reconstruct source: `"\n".join(row.chars for row in E.rows)`
3. Parse with `_PARSER.parse(source.encode())`
4. Reset all `row.hl` to `[HL_NORMAL] * row.render_size`
5. Run `_LANG.query(...).captures(tree.root_node)` to get `(node, capture_name)` pairs
6. For each capture, determine `hl_type`:
   - `@comment` → `HL_COMMENT`
   - `@string` → `HL_STRING`
   - `@number` → `HL_NUMBER`
   - `@function` → `HL_FUNCTION`
   - `@type` → `HL_TYPE`
   - `@identifier` → `HL_KEYWORD` if `node.text.decode() in PYTHON_KEYWORDS` else skip
7. For each token, iterate its rows (`node.start_point` to `node.end_point`):
   - Convert chars-space cols to render-space cols via `_cx_to_rx()`
   - Fill `E.rows[row_idx].hl[rx_start:rx_end]` with `hl_type`

### `PYTHON_KEYWORDS` set
All Python keywords: `False`, `None`, `True`, `and`, `as`, `assert`, `async`, `await`, `break`, `class`, `continue`, `def`, `del`, `elif`, `else`, `except`, `finally`, `for`, `from`, `global`, `if`, `import`, `in`, `is`, `lambda`, `nonlocal`, `not`, `or`, `pass`, `raise`, `return`, `try`, `while`, `with`, `yield`.

---

## Step 4: Modify `editor_draw_rows()` — `src/mini/editor.py`

Replace the single `ab.append(content)` call with a per-character loop that emits ANSI color codes when the highlight type changes:

```python
row = E.rows[file_row]
visible = row.render[E.col_offset : E.col_offset + length]
if row.hl:
    hl_slice = row.hl[E.col_offset : E.col_offset + length]
    current_hl = -1
    for char, hl_type in zip(visible, hl_slice):
        if hl_type != current_hl:
            ab.append(HL_COLORS[hl_type])
            current_hl = hl_type
        ab.append(char)
    ab.append("\x1b[39m")  # reset fg at end of line
else:
    ab.append(visible)
```

Import `HL_COLORS` from `highlight.py` at the top of `editor.py`.

---

## Step 5: Call `update_syntax()` — `src/mini/editor.py`

At the **top** of `editor_refresh_screen()`, before `editor_scroll()`:

```python
from mini.highlight import update_syntax, HL_COLORS
...
def editor_refresh_screen(E: EditorConfig):
    update_syntax(E)
    editor_scroll(E)
    ...
```

Tree-sitter is fast enough (sub-millisecond for typical files) that re-parsing every frame is fine for a first implementation.

---

## Critical files

| File | Change |
|------|--------|
| `src/mini/types.py` | Add `hl: list[int]` to `EditorRow` |
| `src/mini/highlight.py` | **New** — tree-sitter parser, query, `update_syntax()` |
| `src/mini/editor.py` | `editor_draw_rows()` uses hl; `editor_refresh_screen()` calls `update_syntax()` |
| `pyproject.toml` / `uv.lock` | Updated by `uv add tree-sitter tree-sitter-python` |

---

## Verification

1. `git checkout -b expr/tree-sitter`
2. `uv add tree-sitter tree-sitter-python`
3. `uv run mini src/mini/editor.py` — open the editor on its own source file
4. Confirm: comments appear in dark gray, strings in green, keywords in yellow, numbers in cyan, function names in bright blue, class names in magenta
5. Edit the file (insert/delete chars) and confirm highlighting updates on the next keyframe
6. Open a non-`.py` file and confirm no highlighting / no crashes
