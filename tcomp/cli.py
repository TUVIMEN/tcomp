#!/usr/bin/env python
# by Dominik Stanisław Suchora <hexderm@gmail.com>
# License: GNU GPLv3

import sys
import os
import argparse
from importlib.metadata import version

from .tcomp import exec

__version__ = version(__package__ or __name__)


def valid_directory(directory):
    if directory != "":
        if not os.path.exists(directory):
            raise FileNotFoundError(directory)
        if not os.path.isdir(directory):
            raise Exception('"{}" is not a directory'.format(directory))
    return directory


def argparser():
    parser = argparse.ArgumentParser(
        description="A simple html templater utility",
        add_help=False,
    )
    parser.add_argument("infile", nargs="?", type=str, default="")

    parser.add_argument("outfile", nargs="?", type=str, default="")

    general = parser.add_argument_group("General")
    general.add_argument(
        "-h",
        "--help",
        action="help",
        help="Show this help message and exit",
    )
    general.add_argument(
        "-v",
        "--version",
        action="version",
        version=__version__,
        help="Print program version and exit",
    )

    general.add_argument(
        "-p",
        "--path",
        metavar="DIR",
        type=valid_directory,
        default="",
        help="set alternative source file directory to DIR",
    )

    general.add_argument(
        "-P",
        "--root-path",
        metavar="DIR",
        type=valid_directory,
        default=os.getcwd(),
        help="set root path to DIR",
    )

    general.add_argument(
        "-s",
        "--static",
        action="store_true",
        help="compile in static mode",
    )
    general.add_argument(
        "-d",
        "--dynamic",
        action="store_true",
        help="compile in dynamic mode",
    )

    return parser


def cli(argv: list[str]):
    args = argparser().parse_args(argv)

    dynamic = not args.static
    if args.static and args.dynamic:
        dynamic = True

    infile = sys.stdin.buffer
    outfile = sys.stdout.buffer

    if args.infile != "":
        infile = open(args.infile, "rb")

    if args.path != "":
        path = args.path
    elif args.infile != "":
        path = os.path.dirname(args.infile)
    else:
        path = args.root_path

    if args.outfile != "":
        outfile = open(args.outfile, "wb")

    outfile.write(exec(infile.read(), dynamic, path, args.root_path))

    if infile is not sys.stdin.buffer:
        infile.close()
    if infile is not sys.stdout.buffer:
        outfile.close()
