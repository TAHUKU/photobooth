
"""
📸 Python Photobooth App
Main entry point for the application.
"""

import sys
import os

# Ensure the project root is in sys.path for module imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from modules.ui import PhotoboothUI


def main():
    """Initialize and run the Photobooth application."""
    root = ctk.CTk()
    app = PhotoboothUI(root)

    # Cleanup on window close
    def on_closing():
        app.stop()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)

    try:
        root.mainloop()
    except KeyboardInterrupt:
        app.stop()
        sys.exit(0)


if __name__ == "__main__":
    main()