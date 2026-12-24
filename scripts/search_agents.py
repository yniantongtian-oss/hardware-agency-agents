"""Search the checked-in hardware role and design review catalog offline."""

import argparse
import json
import unicodedata
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "catalog" / "agents.json"


def normalize(text: str) -> str:
    return unicodedata.normalize("NFKC", text).casefold()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    try:
        records = json.loads(CATALOG.read_text(encoding="utf-8"))["agents"]
        domains = sorted({item["domain"] for item in records})
        tools = sorted({tool for item in records for tool in item["tools"]})
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(f"Cannot read {CATALOG}: {exc}")

    parser.add_argument("terms", nargs="*", help="match every term, ignoring case")
    parser.add_argument("--lang", choices=["en", "zh", "all"], default="all")
    parser.add_argument("--domain", choices=domains)
    parser.add_argument("--kind", choices=["role", "review"])
    parser.add_argument(
        "--tool",
        action="append",
        choices=tools,
        default=[],
        metavar="ID",
        help="required tool ID (repeat to require multiple tools)",
    )
    parser.add_argument("--limit", type=int, help="maximum number of results")
    parser.add_argument(
        "--json", action="store_true", help="print matching catalog records"
    )
    args = parser.parse_intermixed_args(argv)
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")

    terms = [normalize(term) for term in args.terms]
    matches = []
    for item in records:
        if args.lang != "all" and item["language"] != args.lang:
            continue
        if args.domain and item["domain"] != args.domain:
            continue
        if args.kind and item["kind"] != args.kind:
            continue
        if not all(tool in item["tools"] for tool in args.tool):
            continue
        fields = [
            item[key] for key in ("id", "name", "domain", "summary", "description")
        ]
        searchable = normalize("\n".join(fields + item["tools"]))
        if all(term in searchable for term in terms):
            matches.append(item)
            if len(matches) == args.limit:
                break

    if args.json:
        print(json.dumps(matches, ensure_ascii=False, indent=2))
    elif not matches:
        print("No matching agents.")
    else:
        for item in matches:
            print(f"{item['id']}  {item['name']}  [{item['language']}, {item['kind']}]")
            print(f"  {item['summary']}\n  {item['path']}")


if __name__ == "__main__":
    main()
