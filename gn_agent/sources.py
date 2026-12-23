import re
from pathlib import Path

from .contracts import digest, require, text


def _without_comments(src):
    out = []
    depth = i = 0
    while i < len(src):
        if not depth and src[i] == '"':
            s = i
            i += 1
            while i < len(src) and src[i] != '"':
                i += 2 if src[i] == "\\" else 1
            out.append(src[s:i+1])
            i += 1
        elif src.startswith("/-", i):
            depth += 1
            i += 2
            out.append("  ")
        elif depth and src.startswith("-/", i):
            depth -= 1
            i += 2
            out.append("  ")
        elif not depth and src.startswith("--", i):
            end = src.find("\n", i)
            end = len(src) if end < 0 else end
            out.append(" " * (end - i))
            i = end
        else:
            out.append(" " if depth and src[i] != "\n" else src[i])
            i += 1
    require(depth == 0, "Unclosed Lean block comment")
    return "".join(out)


def snapshot(args):
    files = [p.resolve(strict=True) for p in args.files]
    docs, seen = [], set()
    lean = any(p.suffix.lower() == ".lean" for p in files)
    root = args.lean_root.resolve(strict=True) if args.lean_root else None
    if lean:
        require(root and root.is_dir() and args.theorem and args.statement,
                "Lean needs --lean-root, --theorem and --statement")
        require(files[0].suffix == ".lean" and files[0].is_relative_to(root),
                "Pass the file containing the target first, inside the Lean root")
    else:
        require(not (root or args.theorem or args.statement), "Supply a .lean file first")

    def add(path):
        path = path.resolve(strict=True)
        if path in seen:
            return
        seen.add(path)
        require(path.is_file(), f"Expected a regular file: {path.name}")
        raw = path.read_bytes()
        src = text(raw.decode("utf-8-sig").replace("\r\n", "\n"))
        require("\x00" not in src, "Use UTF-8 text sources")
        formal = path.suffix == ".lean"
        if formal:
            require(path.is_relative_to(root), "Lean module outside --lean-root")
        name = path.relative_to(root).as_posix() if formal else path.name
        docs.append(dict(id=len(docs)+1, name=name, sha256=digest(raw), text=src))
        if formal:
            code = _without_comments(src)
            for m in re.finditer(r"(?m)^[ \t]*(?:(?:public|meta|private)\s+)*import[ \t]+(.+)$", code):
                for mod in m[1].split():
                    if mod == "all":
                        continue
                    require(re.fullmatch(r"[\w']+(?:\.[\w']+)*", mod),
                            f"Unsupported import syntax in {name}: {mod}")
                    rel = Path(*mod.split(".")).with_suffix(".lean")
                    file = root / rel
                    if file.is_file():
                        add(file)
                    elif (root / rel.parts[0]).is_dir() or mod.split(".")[0] == files[0].relative_to(root).parts[0]:
                        raise ValueError(f"Missing project import {mod}")
                    elif mod not in external:
                        external.append(mod)

    external = []
    for path in files:
        add(path)
    task = dict(question=text(args.question), audience=text(args.reader), language=text(args.language))
    if args.limit is not None:
        require(args.limit > 0, "Length preference must be positive")
        task["preferred_nonspace_characters"] = args.limit
    if lean:
        target = text(args.theorem, inline=True)
        statement = text(args.statement.read_text(encoding="utf-8-sig").strip())
        code = _without_comments(docs[0]["text"])
        leaf = re.escape(target.split(".")[-1])
        pattern = rf"(?s)^(?:theorem|lemma)\s+(?:{re.escape(target)}|{leaf})(?=\s|:|\()"
        require(re.match(pattern, statement) and code.count(statement) == 1,
                "Supply the exact unique Lean header, from theorem/lemma through its type")
        before, after = code.split(statement)
        require((not before or before[-1].isspace()) and after.lstrip().startswith(":="),
                "Expected an exact header immediately before :=")
        task["formal_target"] = {"declaration": target, "statement": statement,
                                 "module": docs[0]["name"], "external_imports": external,
                                 "verification": "Source snapshot only. No compiler run."}
    return {"task": task, "documents": docs}
