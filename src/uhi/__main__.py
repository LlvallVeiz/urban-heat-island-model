"""Allow ``python -m uhi ...``."""
from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
