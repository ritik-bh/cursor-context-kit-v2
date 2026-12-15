import argparse
import sys

from context_index.paths import VERSION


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
    print(f"{args.command}: not implemented", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())