# kbf-treesitter

Syntax-level **import extraction** for any language that has a tree-sitter grammar — the level-0.5 backend of the [knowledge framework](https://github.com/nacfson/knowledge-framework).

```python
from kbf_treesitter import extract
extract("cmd/gateway/main.go")
# {"imports": ["context", "fmt", "nacfson_pipeline/gateway/internal/auth", ...],
#  "language": "go", "error": None}
```

## Why this exists

Import edges from regex miss nothing and understand nothing: text inside a template literal or a comment looks exactly like an import. Import edges from a build system are exact but exist for ten languages. This package sits between them — a real parse tree, one small pack per language, no resolution.

It **does not resolve**: `{internal, external, unresolved}` is the caller's job, so native backends (go list, ast), tree-sitter and regex are all compared on identical output shapes.

## Contract

| Field | Meaning |
| :--- | :--- |
| `imports` | Go/JS: list of strings. Python: `[dots, module]` pairs (`["." , ""]` = `from . import x`) |
| `language` | grammar used |
| `error` | `None`, `"syntax errors recovered"`, `"unsupported language"`, `"no import pack for this grammar"`, or the exception |

Batch CLI (one process for a whole repo):

```sh
echo '{"files":[{"path":"/abs/a.go","lang":"go"}]}' | python -m kbf_treesitter.cli
```

Output carries `schema_version`, `producer`, `producer_version` so a consumer can pin compatibility.

## Packs

| Language | Grammar | Handles |
| :--- | :--- | :--- |
| Go | `tree-sitter-go` | grouped + single imports, aliases, raw strings |
| Python | `tree-sitter-python` | `import`, `from … import`, relative levels, `from __future__` |
| JS/TS | `tree-sitter-javascript`, `-typescript` | static imports, re-exports, `require()`, dynamic `import()` |

A new language is one function in `packs.py` plus a fixture — not a parser.

## Parity (measured, not claimed)

Against the regex backend over the two pilot repos:

| Language | Files | Identical | Differences |
| :--- | ---: | ---: | :--- |
| Go | 102 | 102 | 0 |
| Python | 79 | 79 | 0 |
| TS/JS | 88 | 85 | 3 — all **regex false positives**: imports inside template literals (`const s = \`import x from "react"\``) that this backend correctly ignores |

So the tier does not just add coverage; it removes edges that were never there.

## Install

```sh
python -m venv .venv && . .venv/bin/activate
pip install -e '.[all]'      # or '.[go]', '.[python]', '.[javascript]', '.[typescript]'
python -m unittest discover -s tests
```

## Consumed by

`knowledge-framework` → `adapters.ts_batch()` → backend ladder `native > tree-sitter > regex`, recorded per language in `deps.json.resolution`.
