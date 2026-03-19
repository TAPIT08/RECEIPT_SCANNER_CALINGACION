"""Application entry point."""

import tkinter as tk

from src.gui import ReceiptScannerApp


if __name__ == "__main__":
    root = tk.Tk()
    app = ReceiptScannerApp(root)
    root.mainloop()
