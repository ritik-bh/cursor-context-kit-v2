import argparse
import sys

from context_index.paths import VERSION

def cmd_reindex():
    from context_index import indexer

    files, sections, chunks = indexer.scan()
    print(f"files={files} sections={len(sections)} chunks={chunks}", file=sys.stderr)
    return 0

def main(argv=None):
    parser = argparse.ArgumentParser(prog="ctx")
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(dest="command")
    for name in ("query", "section", "reindex", "map", "eval"):
        sub.add_parser(name)

    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    if args.command == "reindex":
        return cmd_reindex()
    
    print(f"{args.command}: not implemented", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())