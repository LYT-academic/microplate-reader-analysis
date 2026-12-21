import argparse
import sys

from .config import load_config
from .pipeline import run_analysis
from .schema import read_layout, read_readings, validate_inputs


def _add_inputs(parser):
    parser.add_argument("--readings", required=True)
    parser.add_argument("--layout", required=True)
    parser.add_argument("--config", required=True)


def build_parser():
    parser = argparse.ArgumentParser(prog="enzyme-assay")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="run the full analysis and write tables, figures and reports")
    _add_inputs(run)
    run.add_argument("--out", required=True)
    run.add_argument("--no-figures", action="store_true")
    check = commands.add_parser("validate", help="check the input files only")
    _add_inputs(check)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "validate":
            warnings = validate_inputs(read_readings(args.readings), read_layout(args.layout), load_config(args.config))
            for warning in warnings:
                print(f"warning [{warning['category']}] {warning['subject']}: {warning['message_en']}", file=sys.stderr)
            print("input check passed")
        else:
            run_analysis(args.readings, args.layout, args.config, args.out, make_figures=not args.no_figures)
            print(f"analysis finished, results in {args.out}")
    except ValueError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
