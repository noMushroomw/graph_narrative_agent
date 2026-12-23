import argparse
from pathlib import Path
import subprocess
import sys

from . import flow
from .contracts import text, require
from .session import Session, approved, Blocked, Pending
from .sources import snapshot


def parser():
    p = argparse.ArgumentParser(prog="gn", description="Explain the supplied argument in its original scope.")
    sub = p.add_subparsers(dest="mode", required=True)
    for mode, description in [
        ("run", "Build and audit a new guide"),
        ("expand", "Answer a question about an accepted guide"),
        ("evaluate", "Measure action recovery on an accepted guide"),
        ("resume", "Continue a pending job"),
    ]:
        cmd = sub.add_parser(mode, help=description)
        if mode == "run":
            cmd.add_argument("files", type=Path, nargs="+")
            cmd.add_argument("--question", required=True)
            cmd.add_argument("--reader", default="A reader familiar with the field but new to this material")
            cmd.add_argument("--language", default="Use the language of the question")
            cmd.add_argument("--limit", type=int, help="Soft non-whitespace character target, diagram included")
            cmd.add_argument("--lean-root", type=Path, help="Lean project source root for local imports")
            cmd.add_argument("--theorem", help="Qualified Lean declaration name")
            cmd.add_argument("--statement", type=Path, help="UTF-8 file containing the exact Lean header")
        if mode in ("expand", "evaluate"):
            cmd.add_argument("guide_run", type=Path)
        if mode == "expand":
            cmd.add_argument("--section", required=True, type=int)
            cmd.add_argument("--ask", required=True)
        if mode == "evaluate":
            cmd.add_argument("--retelling", type=Path, help="A supplied retelling instead of a model reader")
        if mode == "resume":
            cmd.add_argument("out", type=Path)
        else:
            cmd.add_argument("--out", required=True, type=Path, help="A new directory")
        model = cmd.add_mutually_exclusive_group()
        model.add_argument("--adapter", type=Path, help="Trusted Python JSON adapter")
        model.add_argument("--codex", action="store_true", help="Use your local Codex CLI for each call")
        model.add_argument("--reply", type=Path, help="Manual JSON envelope for the pending role")
        cmd.add_argument("--timeout", type=int, default=900, help="Per-call timeout in seconds")
    return p


def start(args):
    require(args.timeout > 0, "Timeout must be positive")
    if args.mode == "resume":
        require(not (args.out / "receipt.json").exists(), "Job is closed. Use a fresh directory.")
        return Session(args)
    require(not args.reply, "First create the request, then resume with --reply")
    if args.mode == "run":
        data = snapshot(args)
    else:
        data = approved(args.guide_run)
        if args.mode == "expand":
            data.update(section=args.section, ask=text(args.ask))
            require(1 <= args.section <= len(data["sections"]["sections"]), "Invalid section")
        elif args.retelling:
            data.update(retelling=text(args.retelling.read_text(encoding="utf-8-sig")))
    return Session(args, dict(mode=args.mode, **data))


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        session = start(args)
        result = {"run": flow.run, "expand": flow.expand, "evaluate": flow.evaluate}[session.input["mode"]](session)
        print(session.root / result)
        return 0
    except Pending as error:
        print(error)
        return 0
    except Blocked as error:
        print(error, file=sys.stderr)
        return 3
    except (ValueError, KeyError, OSError, TypeError, subprocess.SubprocessError) as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
