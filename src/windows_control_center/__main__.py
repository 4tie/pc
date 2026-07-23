"""Entry point for Windows Control Center.

Run with:
    python -m windows_control_center
"""

from __future__ import annotations

import sys


def main() -> None:
    """Application entry point."""
    from windows_control_center.app.bootstrap import Bootstrap

    bootstrap = Bootstrap()
    sys.exit(bootstrap.run())


if __name__ == "__main__":
    main()
