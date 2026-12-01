"""CLI: batch extraction for a whole repo.

stdin:  {"files": [{"path": "/abs/a.go", "lang": "go"}, ...]}
stdout: {"schema_version": "1", "producer": "kbf-treesitter", "producer_version": "0.1.0",
         "languages": [...], "files": {path: {"imports": [...], "error": null}}}
"""
from __future__ import annotations

import json
import sys

from . import SCHEMA_VERSION, __version__, available, extract


def main() -> None:
    req = json.load(sys.stdin)
    files = req.get("files") or []
    out = {}
    for f in files:
        out[f["path"]] = extract(f["path"], f.get("lang"))
    json.dump({"schema_version": SCHEMA_VERSION, "producer": "kbf-treesitter",
               "producer_version": __version__, "languages": available(), "files": out},
              sys.stdout)


if __name__ == "__main__":
    main()
