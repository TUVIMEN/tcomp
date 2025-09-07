#!/usr/bin/env python
# by Dominik Stanisław Suchora <hexderm@gmail.com>
# License: GNU GPLv3

import sys
from .cli import cli


def main():
    cli(sys.argv[1:])
