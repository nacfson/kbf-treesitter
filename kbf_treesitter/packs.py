"""Per-language import extraction from a tree-sitter CST.

A pack answers one question: which import specs does this file declare?
It never resolves them — resolution belongs to the caller, so that every
backend (native, tree-sitter, regex) is compared on the same footing.
"""
from __future__ import annotations


def _text(node) -> str:
    return node.text.decode("utf-8", "replace")


def imports_go(root) -> list[str]:
    out = []
    stack = [root]
    while stack:
        n = stack.pop()
        if n.type == "import_spec":
            path = n.child_by_field_name("path") or next(
                (c for c in n.children if c.type in ("interpreted_string_literal", "raw_string_literal")), None)
            if path is not None:
                out.append(_text(path).strip('"`'))
            continue
        stack.extend(n.children)
    return sorted(set(out))


def imports_python(root) -> list[list[str]]:
    """Returns [[dots, module], ...] — same shape as the regex backend uses."""
    out = []
    stack = [root]
    while stack:
        n = stack.pop()
        if n.type == "import_statement":
            for c in n.children:
                if c.type == "dotted_name":
                    out.append(["", _text(c)])
                elif c.type == "aliased_import":
                    name = c.child_by_field_name("name")
                    if name is not None:
                        out.append(["", _text(name)])
            continue
        if n.type == "future_import_statement":
            out.append(["", "__future__"])
            continue
        if n.type == "import_from_statement":
            mod = n.child_by_field_name("module_name")
            if mod is not None:
                txt = _text(mod)
                if mod.type == "relative_import":
                    dots = len(txt) - len(txt.lstrip("."))
                    rest = txt.lstrip(".")
                    out.append(["." * max(dots, 1), rest])
                else:
                    out.append(["", txt])
            else:
                # `from . import x` — the module is the prefix on the statement itself
                txt = _text(n)
                head = txt.split("import")[0].replace("from", "").strip()
                out.append([head or ".", ""])
            continue
        stack.extend(n.children)
    return out


def imports_js(root) -> list[str]:
    out = []
    stack = [root]
    while stack:
        n = stack.pop()
        if n.type in ("import_statement", "export_statement"):
            src = n.child_by_field_name("source")
            if src is None or src.type != "string":
                src = next((c for c in n.children if c.type == "string"), None)
            if src is not None:
                out.append(_text(src).strip("'\"`"))
            continue
        if n.type == "call_expression":
            fn = n.child_by_field_name("function")
            args = n.child_by_field_name("arguments")
            if fn is not None and (fn.type == "import" or _text(fn) == "require") and args is not None:
                for c in args.children:
                    if c.type == "string":
                        out.append(_text(c).strip("'\"`"))
                        break
            continue
        stack.extend(n.children)
    return sorted(set(out))


PACKS = {"go": imports_go, "python": imports_python, "javascript": imports_js,
         "typescript": imports_js, "tsx": imports_js}
