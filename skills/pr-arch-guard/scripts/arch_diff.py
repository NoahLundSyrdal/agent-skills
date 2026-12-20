import argparse
import ast
from collections import defaultdict, deque
from fnmatch import fnmatchcase
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import sys


TS_EXT = (".ts", ".tsx", ".mts", ".cts")
EXT = (".py", ".rs", *TS_EXT)
TOKENS = re.compile(
    r"//[^\n]*|/\*[\s\S]*?\*/|"
    r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\\n])*'|(?:\x60)(?:\\.|[^\x60\\])*(?:\x60))"""
    r"|[A-Za-z_][A-Za-z_0-9]*|::|[^\s]"
)
TS_PATH = re.compile(r"""['"](\.{1,2}/[^'"\\]+)['"]""")
RUST_PATH = re.compile(r"[A-Za-z_]\w*(?:::[A-Za-z_]\w*)*")


def git(repo, *args, data=None):
    return subprocess.run(["git", "-C", str(repo), *args], input=data,
                          capture_output=True, check=True).stdout


def revision(repo, name):
    return git(repo, "rev-parse", "--verify", "--end-of-options",
               f"{name}^{{commit}}").decode().strip()


def sources(repo, rev):
    objects = {}
    for entry in git(repo, "ls-tree", "-r", "-z", rev).split(b"\0"):
        if not entry:
            continue
        info, path = entry.split(b"\t", 1)
        mode, kind, oid = info.split()
        name = os.fsdecode(path)
        if kind == b"blob" and mode.startswith(b"100") and name.endswith(EXT):
            objects[name] = oid
    if not objects:
        return
    unique = list(dict.fromkeys(objects.values()))
    data = git(repo, "cat-file", "--batch", data=b"\n".join(unique) + b"\n")
    cursor = 0
    blobs = {}
    for oid in unique:
        end = data.index(b"\n", cursor)
        actual, kind, size = data[cursor:end].split()
        if actual != oid or kind != b"blob":
            raise ValueError("unexpected Git blob response")
        cursor = end + 1
        end = cursor + int(size)
        blobs[oid] = data[cursor:end]
        cursor = end + 1
    for name, oid in objects.items():
        yield name, blobs[oid]


def python_module(path, roots):
    for root in roots:
        prefix = "" if root == "." else root + "/"
        if path.startswith(prefix):
            local = path[len(prefix):-3].split("/")
            if local[-1] == "__init__":
                local.pop()
            return ".".join(local)
    return ""


def python_refs(source, module, package_init):
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield (alias.name,), node.lineno
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                parent = module.split(".") if module else []
                trim = node.level - (1 if package_init else 0)
                if trim >= len(parent):
                    continue
                if trim:
                    parent = parent[:-trim]
                if node.module:
                    parent.append(node.module)
                base = ".".join(parent)
            else:
                base = node.module
            if base:
                for alias in node.names:
                    yield (f"{base}.{alias.name}", base), node.lineno


def tokens(source):
    line = 1
    end = 0
    for match in TOKENS.finditer(source):
        line += source.count("\n", end, match.start())
        value = match.group()
        if not value.startswith(("//", "/*")):
            yield value, line
        line += value.count("\n")
        end = match.end()


def ts_refs(source):
    ts = list(tokens(source))
    for i, (value, line) in enumerate(ts):
        if value not in ("import", "export") or i + 1 == len(ts):
            continue
        target = ts[i + 1][0] if value == "import" else ""
        if not target or target[0] not in "\"'":
            if ts[i + 1][0] in (".", "(", "default", "function", "class",
                                "const", "let", "var", "interface", "enum"):
                continue
            for j in range(i + 1, len(ts) - 1):
                token = ts[j][0]
                if token in (";", "import", "export", "=", "("):
                    break
                if token == "from":
                    target = ts[j + 1][0]
                    break
        match = TS_PATH.fullmatch(target)
        if match:
            yield match[1], line


def ts_targets(path, target, available):
    name = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
    options = [name, *(name + ext for ext in TS_EXT),
               *(name + "/index" + ext for ext in TS_EXT)]
    remaps = {".js": (".ts", ".tsx"), ".jsx": (".tsx", ".ts"),
              ".mjs": (".mts",), ".cjs": (".cts",)}
    stem, ext = posixpath.splitext(name)
    options.extend(stem + suffix for suffix in remaps.get(ext, ()))
    return [option for option in options if option in available]


def rust_refs(source):
    ts = list(tokens(source))
    for i, (value, line) in enumerate(ts):
        if value == "mod" and i + 2 < len(ts) and ts[i + 2][0] == ";":
            yield ("mod", ts[i + 1][0]), line
        if value != "use":
            continue
        parts = []
        for token, _ in ts[i + 1:]:
            if token == "::" or re.fullmatch(r"[A-Za-z_]\w*", token) and token != "as":
                parts.append(token)
            else:
                break
        name = "".join(parts).removesuffix("::")
        if RUST_PATH.fullmatch(name):
            yield ("use", name), line


def rust_root(path, roots):
    return next((root for root in roots if path.startswith(root + "/")), None)


def rust_targets(path, target, root, available):
    kind, name = target
    local = PurePosixPath(path[len(root) + 1:])
    owner = local.parts[:-1] if local.name in ("main.rs", "lib.rs", "mod.rs") else (
        *local.parts[:-1], local.stem
    )
    if kind == "mod":
        parts = [*owner, name]
        floor = len(parts)
    else:
        parts = name.split("::")
        if parts[0] == "crate":
            parts.pop(0)
        elif parts[0] == "self":
            parts = [*owner, *parts[1:]]
        elif parts[0] == "super":
            prefix = list(owner)
            while parts and parts[0] == "super":
                if not prefix:
                    return []
                prefix.pop()
                parts.pop(0)
            parts = [*prefix, *parts]
        floor = 1
    for count in range(len(parts), floor - 1, -1):
        prefix = f"{root}/" + "/".join(parts[:count])
        matches = [p for p in (prefix + ".rs", prefix + "/mod.rs") if p in available]
        if matches:
            return matches
    return []


def graph(repo, rev, python_roots):
    files = dict(sources(repo, rev))
    modules = defaultdict(list)
    py_names = {}
    for path in files:
        if path.endswith(".py"):
            module = python_module(path, python_roots)
            py_names[path] = module
            if module:
                modules[module].append(path)
    roots = sorted({path.rsplit("/", 1)[0] for path in files
                    if path in ("src/main.rs", "src/lib.rs")
                    or path.endswith(("/src/main.rs", "/src/lib.rs"))},
                   key=lambda root: (-len(root), root))
    edges = {}
    diagnostics = []
    for path, source in files.items():
        try:
            if path.endswith(".py"):
                refs = python_refs(source, py_names[path], path.endswith("/__init__.py"))
            elif path.endswith(TS_EXT):
                refs = ts_refs(source.decode("utf-8-sig"))
            else:
                root = rust_root(path, roots)
                if root is None:
                    continue
                refs = rust_refs(source.decode("utf-8-sig"))
            for target, line in refs:
                if path.endswith(".py"):
                    matches = next((modules[name] for name in target if name in modules), [])
                elif path.endswith(TS_EXT):
                    matches = ts_targets(path, target, files)
                else:
                    matches = rust_targets(path, target, root, files)
                if len(matches) > 1:
                    diagnostics.append(f"{path}:{line}: ambiguous import {target!r}: {matches}")
                elif matches and matches[0] != path:
                    edge = path, matches[0]
                    edges[edge] = min(line, edges.get(edge, line))
                elif matches and path.endswith(TS_EXT):
                    edges[path, path] = line
        except (SyntaxError, UnicodeError) as exc:
            diagnostics.append(f"{path}: {exc}")
    return edges, diagnostics


def adjacency(edges, reverse=False):
    links = defaultdict(list)
    for src, dst in sorted(edges):
        if reverse:
            src, dst = dst, src
        links[src].append(dst)
    return links


def parents(links, start, stop=None):
    visited = {start: None}
    queue = deque([start])
    while queue:
        source = queue.popleft()
        if source == stop:
            break
        for neighbor in links.get(source, ()):
            if neighbor not in visited:
                visited[neighbor] = source
                queue.append(neighbor)
    return visited


def chain(links, start, end):
    visited = parents(links, start, stop=end)
    if end not in visited:
        return None
    path = [end]
    while path[-1] != start:
        path.append(visited[path[-1]])
    return list(reversed(path))


def diff(repo, base, head, python_roots, rules):
    old, base_diagnostics = graph(repo, base, python_roots)
    new, head_diagnostics = graph(repo, head, python_roots)
    added = sorted(new.keys() - old.keys())
    removed = sorted(old.keys() - new.keys())

    def edge(src, dst, lines):
        return {"source": src, "target": dst, "line": lines[src, dst]}

    old_links, new_links = adjacency(old), adjacency(new)
    cycles, violations = [], []
    for src, dst in added:
        path = chain(new_links, dst, src)
        if path and (src == dst or not chain(old_links, dst, src) or not chain(old_links, src, dst)):
            cycles.append({**edge(src, dst, new), "path": [src, *path]})
        for source_pattern, target_pattern in rules:
            if fnmatchcase(src, source_pattern) and fnmatchcase(dst, target_pattern):
                violations.append({**edge(src, dst, new),
                                   "rule": f"{source_pattern}:{target_pattern}"})
    paths = git(repo, "diff", "--no-renames", "--name-only", "-z", base, head, "--")
    changed = [os.fsdecode(p) for p in paths.split(b"\0") if p]
    old_reverse = adjacency(old, reverse=True)
    new_reverse = adjacency(new, reverse=True)
    impact = {}
    for path in changed:
        if path.endswith(EXT):
            impact[path] = {
                "base_importers": sorted(parents(old_reverse, path).keys() - {path}),
                "head_importers": sorted(parents(new_reverse, path).keys() - {path}),
            }
    return {
        "base": base, "head": head, "changed_files": changed,
        "added_edges": [edge(src, dst, new) for src, dst in added],
        "removed_edges": [edge(src, dst, old) for src, dst in removed],
        "cycles": cycles, "boundary_violations": violations, "impact": impact,
        "diagnostics": {"base": base_diagnostics, "head": head_diagnostics},
    }


def forbid(value):
    parts = value.split(":")
    if len(parts) != 2 or not all(parts):
        raise argparse.ArgumentTypeError("use SOURCE:DESTINATION globs")
    return parts


def main():
    parser = argparse.ArgumentParser(description="Compare local static dependency edges at Git commits.")
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--base", required=True, help="merge base or another explicit baseline")
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--python-root", action="append", default=[])
    parser.add_argument("--forbid", action="append", type=forbid, default=[])
    args = parser.parse_args()
    try:
        roots = tuple(dict.fromkeys([*(posixpath.normpath(p) for p in args.python_root), "src", "."]))
        base, head = revision(args.repo, args.base), revision(args.repo, args.head)
        result = diff(args.repo, base, head, roots, args.forbid)
    except subprocess.CalledProcessError as exc:
        print(f"Git error: {os.fsdecode(exc.stderr).strip()}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(bool(result["cycles"] or result["boundary_violations"]))


if __name__ == "__main__":
    sys.exit(main())
