"""
gui.py

This file handles the graphical user interface of the File Organizer.
It takes the folder path from the user and passes it to FileOrganizer
for processing. After the files are organized, it displays the results
to the user. The actual file-organizing logic is kept in organizer.py,
which makes the code easier to manage and test separately.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

from organizer import FileOrganizer


class FileOrganizerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("File Organizer")
        self.root.geometry("560x420")

        tk.Label(root, text="File Organizer", font=("Segoe UI", 16, "bold")).pack(pady=10)

        path_frame = tk.Frame(root)
        path_frame.pack(fill="x", padx=10)
        self.path_var = tk.StringVar()
        tk.Entry(path_frame, textvariable=self.path_var).pack(side="left", fill="x", expand=True)
        tk.Button(path_frame, text="Browse", command=self.browse).pack(side="left", padx=5)

        tk.Button(root, text="Organize", command=self.organize, bg="#4CAF50", fg="white")\
            .pack(pady=10)

        self.status_label = tk.Label(root, text="Select a folder to begin.")
        self.status_label.pack()

        self.result_box = scrolledtext.ScrolledText(root, height=14)
        self.result_box.pack(fill="both", expand=True, padx=10, pady=10)

    def browse(self):
        chosen = filedialog.askdirectory()
        if chosen:
            self.path_var.set(chosen)

    def organize(self):
        target = self.path_var.get().strip()
        if not target:
            messagebox.showwarning("No folder selected", "Please choose a folder first.")
            return

        self.result_box.delete("1.0", tk.END)
        self.status_label.config(text="Organizing...")
        self.root.update_idletasks()

        try:
            organizer = FileOrganizer(target)
            results = organizer.organize()
        except (FileNotFoundError, NotADirectoryError) as exc:
            messagebox.showerror("Invalid folder", str(exc))
            self.status_label.config(text="Failed.")
            return

        moved = sum(1 for r in results if r.status == "moved")
        errors = [r for r in results if r.status == "error"]

        for r in results:
            if r.status == "moved":
                line = f"[OK]    {r.source.name} -> {r.detail}/\n"
            else:
                line = f"[ERROR] {r.source.name}: {r.detail}\n"
            self.result_box.insert(tk.END, line)

        self.status_label.config(
            text=f"Done. {moved} file(s) moved, {len(errors)} error(s)."
        )


def launch():
    root = tk.Tk()
    FileOrganizerApp(root)
    root.mainloop()
