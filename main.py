#!/usr/bin/env python3
"""
IRIS Protocol - GUI Application Entry Point

Launch the graphical user interface for IRIS Protocol encryption.

Usage:
    python main.py
"""

from gui import IRISApp


def main():
    """Launch the IRIS Protocol GUI application."""
    app = IRISApp()
    app.mainloop()


if __name__ == "__main__":
    main()
