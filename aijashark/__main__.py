"""Allows running the package with ``python -m aijashark``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
