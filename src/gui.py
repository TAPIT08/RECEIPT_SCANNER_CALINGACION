"""Tkinter GUI for the receipt scanner prototype."""

from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .file_handler import collect_input_files
from .processor import ReceiptProcessor


class ReceiptScannerApp:
    """Simple desktop UI for selecting receipts and processing them."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Receipt Scanner Prototype")
        self.root.geometry("760x460")

        self.selected_files: list[str] = []
        self.selected_folder: str | None = None

        self.status_var = tk.StringVar(value="Ready")
        self.progress_var = tk.DoubleVar(value=0)

        self._build_ui()

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Receipt OCR and Data Extraction", font=("Segoe UI", 14, "bold")).pack(anchor=tk.W)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=12)

        ttk.Button(btn_frame, text="Upload Files", command=self.select_files).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_frame, text="Select Folder", command=self.select_folder).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_frame, text="Process", command=self.start_processing).pack(side=tk.LEFT)

        self.selection_label = ttk.Label(frame, text="No files selected")
        self.selection_label.pack(anchor=tk.W, pady=(4, 8))

        self.listbox = tk.Listbox(frame, height=12)
        self.listbox.pack(fill=tk.BOTH, expand=True)

        self.progress = ttk.Progressbar(frame, variable=self.progress_var, maximum=100)
        self.progress.pack(fill=tk.X, pady=(12, 6))

        self.status_label = ttk.Label(frame, textvariable=self.status_var)
        self.status_label.pack(anchor=tk.W)

    def select_files(self) -> None:
        paths = filedialog.askopenfilenames(
            title="Select receipt files",
            filetypes=[
                ("Receipt files", "*.pdf *.png *.jpg *.jpeg"),
                ("PDF files", "*.pdf"),
                ("Image files", "*.png *.jpg *.jpeg"),
            ],
        )

        if paths:
            self.selected_files = list(paths)
            self._refresh_selection_view()

    def select_folder(self) -> None:
        folder = filedialog.askdirectory(title="Select folder with receipts")
        if folder:
            self.selected_folder = folder
            self._refresh_selection_view()

    def _refresh_selection_view(self) -> None:
        self.listbox.delete(0, tk.END)

        for f in self.selected_files:
            self.listbox.insert(tk.END, f"FILE: {f}")

        if self.selected_folder:
            self.listbox.insert(tk.END, f"FOLDER: {self.selected_folder}")

        file_count = len(self.selected_files)
        folder_text = f" + folder ({Path(self.selected_folder).name})" if self.selected_folder else ""
        self.selection_label.config(text=f"Selected {file_count} file(s){folder_text}")

    def _update_progress(self, current: int, total: int) -> None:
        value = (current / total) * 100 if total else 0
        self.progress_var.set(value)
        self.root.update_idletasks()

    def _update_status(self, text: str) -> None:
        self.status_var.set(text)
        self.root.update_idletasks()

    def start_processing(self) -> None:
        files = collect_input_files(self.selected_files, self.selected_folder)
        if not files:
            messagebox.showwarning("No input", "Please upload files or choose a folder first.")
            return

        self.progress_var.set(0)
        self._update_status(f"Starting processing of {len(files)} file(s)...")

        def worker() -> None:
            processor = ReceiptProcessor()
            summary = processor.process_files(
                files,
                progress_callback=self._update_progress,
                status_callback=self._update_status,
            )

            message = (
                f"Completed.\n"
                f"Success: {summary['success']}\n"
                f"Failed: {summary['failed']}\n"
                f"Rows added: {summary['appended']}\n\n"
                f"Excel: {summary['excel_file']}\n"
                f"Log: {summary['log_file']}"
            )
            self.root.after(0, lambda: messagebox.showinfo("Processing Complete", message))

        threading.Thread(target=worker, daemon=True).start()
