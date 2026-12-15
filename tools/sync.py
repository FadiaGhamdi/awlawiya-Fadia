"""Compare notebook file literals with the project without running notebook code."""

import argparse
import ast
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
project = (root / "awlawiya-project").resolve()
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--write", action="store_true", help="Replace matching project files from notebook"
)
args = parser.parse_args()
notebook = json.loads((root / "Awlawiya_FadiaGhamdi.ipynb").read_text(encoding="utf-8"))
files = {}
for cell in notebook["cells"]:
    code = "".join(cell["source"])
    if cell["cell_type"] != "code" or not code.startswith("# project-file"):
        continue
    (stmt,) = ast.parse(code).body
    call = stmt.value
    if (
        not isinstance(call, ast.Call)
        or not isinstance(call.func, ast.Name)
        or call.func.id != "write"
    ):
        raise ValueError("Expected a write call")
    name, content = map(ast.literal_eval, call.args)
    path = (project / name).resolve()
    if project not in path.parents or path in files or not isinstance(content, str):
        raise ValueError(name)
    files[path] = content
if not files:
    raise SystemExit("No marked files found")
diff = []
for path, text in files.items():
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        diff.append(str(path.relative_to(project)))
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
if diff and not args.write:
    raise SystemExit("Notebook and project differ: " + ", ".join(diff))
print(len(files), "notebook files checked.", "Updated:" if args.write else "", *diff)
