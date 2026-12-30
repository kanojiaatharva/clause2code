"""Allow execution via `python -m clause2code`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
