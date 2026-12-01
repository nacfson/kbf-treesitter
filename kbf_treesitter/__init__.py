"""kbf-treesitter — syntax-level import extraction for any language with a grammar.

Contract (one file in, specs out; resolution is the caller's job):

    extract(path, lang) -> {"imports": [...], "language": lang, "error": null|str}

Every spec is either a string (go/js) or a [dots, module] pair (python), matching
how the knowledge-framework regex backend already represents them, so the three
backends are directly comparable.
"""
from __future__ import annotations

import os
from functools import lru_cache

from .packs import PACKS

__version__ = "0.1.0"
SCHEMA_VERSION = "1"

_GRAMMARS = {
    "go": ("tree_sitter_go", "language"),
    "python": ("tree_sitter_python", "language"),
    "javascript": ("tree_sitter_javascript", "language"),
    "typescript": ("tree_sitter_typescript", "language_typescript"),
    "tsx": ("tree_sitter_typescript", "language_tsx"),
}
_EXT = {".go": "go", ".py": "python", ".js": "javascript", ".mjs": "javascript",
        ".cjs": "javascript", ".jsx": "javascript", ".ts": "typescript", ".tsx": "tsx"}


def lang_for(path: str) -> str | None:
    return _EXT.get(os.path.splitext(path)[1])


@lru_cache(maxsize=None)
def _parser(lang: str):
    mod_name, factory = _GRAMMARS[lang]
    mod = __import__(mod_name)
    from tree_sitter import Language, Parser
    return Parser(Language(getattr(mod, factory)()))


def available() -> list[str]:
    out = []
    for lang in _GRAMMARS:
        try:
            _parser(lang)
            out.append(lang)
        except Exception:
            continue
    return out


def extract(path: str, lang: str | None = None) -> dict:
    lang = lang or lang_for(path)
    if not lang or lang not in _GRAMMARS:
        return {"imports": [], "language": lang, "error": "unsupported language"}
    if lang not in PACKS:
        return {"imports": [], "language": lang, "error": "no import pack for this grammar"}
    try:
        src = open(path, "rb").read()
        tree = _parser(lang).parse(src)
        return {"imports": PACKS[lang](tree.root_node), "language": lang,
                "error": None if not tree.root_node.has_error else "syntax errors recovered"}
    except Exception as e:  # missing grammar, unreadable file, ABI mismatch
        return {"imports": [], "language": lang, "error": f"{type(e).__name__}: {e}"}
