from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Sequence


@dataclass(frozen=True)
class Difference:
    path: str
    kind: str
    left: Any = None
    right: Any = None


def _format_path(parts: Sequence[str]) -> str:
    if not parts:
        return "$"
    rendered = "$"
    for part in parts:
        if part.isdigit():
            rendered += f"[{part}]"
        else:
            rendered += f".{part}"
    return rendered


def _is_scalar(value: Any) -> bool:
    return value is None or isinstance(value, (bool, int, float, str))


class JsonDiffer:
    def __init__(self, ignore_keys: Iterable[str] = ()) -> None:
        self.ignore_keys = frozenset(ignore_keys)

    def diff(self, left: Any, right: Any) -> list[Difference]:
        found: list[Difference] = []
        self._walk(left, right, [], found)
        return found

    def _walk(self, left: Any, right: Any, parts: list[str], found: list[Difference]) -> None:
        path = _format_path(parts)
        if type(left) is not type(right):
            found.append(Difference(path, "type_changed", left, right))
            return
        if isinstance(left, dict):
            self._walk_dict(left, right, parts, found)
            return
        if isinstance(left, list):
            self._walk_list(left, right, parts, found)
            return
        if left != right:
            found.append(Difference(path, "changed", left, right))

    def _walk_dict(self, left: dict[str, Any], right: dict[str, Any], parts: list[str], found: list[Difference]) -> None:
        for key in sorted(set(left) | set(right)):
            if key in self.ignore_keys:
                continue
            child_parts = [*parts, key]
            if key not in left:
                found.append(Difference(_format_path(child_parts), "added", None, right[key]))
            elif key not in right:
                found.append(Difference(_format_path(child_parts), "removed", left[key], None))
            else:
                self._walk(left[key], right[key], child_parts, found)

    def _walk_list(self, left: list[Any], right: list[Any], parts: list[str], found: list[Difference]) -> None:
        common = min(len(left), len(right))
        for index in range(common):
            self._walk(left[index], right[index], [*parts, str(index)], found)
        for index in range(common, len(left)):
            found.append(Difference(_format_path([*parts, str(index)]), "removed", left[index], None))
        for index in range(common, len(right)):
            found.append(Difference(_format_path([*parts, str(index)]), "added", None, right[index]))


def load_json(path: str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def format_difference(item: Difference) -> str:
    if item.kind == "changed":
        return f"{item.path}: changed {item.left!r} -> {item.right!r}"
    if item.kind == "type_changed":
        return f"{item.path}: type changed {type(item.left).__name__} -> {type(item.right).__name__}"
    if item.kind == "added":
        return f"{item.path}: added {item.right!r}"
    if item.kind == "removed":
        return f"{item.path}: removed {item.left!r}"
    return f"{item.path}: {item.kind}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jsondiff", description="Compare two JSON documents by structure.")
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("--ignore-keys", nargs="*", default=[], metavar="KEY", help="object keys to skip at any depth")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        left = load_json(args.left)
        right = load_json(args.right)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"jsondiff: {exc}", file=sys.stderr)
        return 2
    differences = JsonDiffer(args.ignore_keys).diff(left, right)
    for item in differences:
        print(format_difference(item))
    return 1 if differences else 0


if __name__ == "__main__":
    raise SystemExit(main())
