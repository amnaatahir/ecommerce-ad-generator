"""Entry point so ``python -m adgen`` invokes the CLI."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
