#!/usr/bin/env python3

"""
Description goes here...
Version: 1.0
Python 3.12+
Date created: September 05th, 2025
Date modified: November 18th, 2025
"""

import gi

gi.require_version("Gtk", "4.0")

from arcanum import main_window


def main():
    """
    Entry point for the application.
    Creates an instance of main_window.MyApp and starts its main event loop
    by calling app.run().
    """

    app = main_window.MyApp()
    app.run()


if __name__ == "__main__":
    main()
