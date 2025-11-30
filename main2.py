import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
import os

class SimpleTextEditor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Untitled - SimpleTextEditor")
        self.geometry("900x600")
        self.minsize(400, 300)

        self.filepath = None
        self._create_widgets()
        self._create_menu()
        self._create_bindings()
        self._update_title()

    def _create_widgets(self):
        # Main text area with scroll
        self.text = ScrolledText(self, wrap="word", undo=True)
        self.text.pack(fill="both", expand=True)

        # Status bar
        self.status = ttk.Label(self, text="No file", anchor="w")
        self.status.pack(fill="x", side="bottom")

    def _create_menu(self):
        menubar = tk.Menu(self)
        # File menu
        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="New", accelerator="Ctrl+N", command=self.new_file)
        file_menu.add_command(label="Open...", accelerator="Ctrl+O", command=self.open_file)
        file_menu.add_command(label="Save", accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(label="Save As...", accelerator="Ctrl+Shift+S", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", accelerator="Ctrl+Q", command=self.on_exit)
        menubar.add_cascade(label="File", menu=file_menu)

        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=False)
        edit_menu.add_command(label="Undo", accelerator="Ctrl+Z", command=self.text.edit_undo)
        edit_menu.add_command(label="Redo", accelerator="Ctrl+Y", command=self.text.edit_redo)
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", accelerator="Ctrl+X", command=lambda: self._event_generate("<<Cut>>"))
        edit_menu.add_command(label="Copy", accelerator="Ctrl+C", command=lambda: self._event_generate("<<Copy>>"))
        edit_menu.add_command(label="Paste", accelerator="Ctrl+V", command=lambda: self._event_generate("<<Paste>>"))
        edit_menu.add_separator()
        edit_menu.add_command(label="Select All", accelerator="Ctrl+A", command=self.select_all)
        menubar.add_cascade(label="Edit", menu=edit_menu)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=False)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.config(menu=menubar)

    def _create_bindings(self):
        # Keyboard shortcuts
        self.bind_all("<Control-n>", lambda e: self.new_file())
        self.bind_all("<Control-o>", lambda e: self.open_file())
        self.bind_all("<Control-s>", lambda e: self.save_file())
        self.bind_all("<Control-S>", lambda e: self.save_as()) # Ctrl+Shift+S
        self.bind_all("<Control-q>", lambda e: self.on_exit())
        self.bind_all("<Control-a>", lambda e: self.select_all())
        self.bind_all("<Control-A>", lambda e: self.select_all())

        self.bind_all("<Control-z>", lambda e: self._safe_call(self.text.edit_undo))
        self.bind_all("<Control-y>", lambda e: self._safe_call(self.text.edit_redo))

        # Update modified flag when typing, so we can prompt to save
        self.protocol("WM_DELETE_WINDOW", self.on_exit)

        # Update status bar when file changes or cursor moves
        self.text.bind("<<Modified>>", self._on_modified)
        self.text.bind("<KeyRelease>", self._update_cursor_status)
        self.text.bind("<ButtonRelease>", self._update_cursor_status)

    def _event_generate(self, seq):
        try:
            self.text.event_generate(seq)
        except tk.TclError:
            pass

    def _safe_call(self, fn):
        try:
            fn()
        except tk.TclError:
            pass

    def new_file(self):
        if not self._maybe_save():
            return
        self.text.delete("1.0", tk.END)
        self.filepath = None
        self._update_title()
        self._update_status("New file")

    def open_file(self):
        if not self._maybe_save():
            return
        path = filedialog.askopenfilename(
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            defaultextension=".txt"
        )
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                self.text.delete("1.0", tk.END)
                self.text.insert(tk.END, content)
                self.filepath = path
                self.text.edit_reset() # clear undo/redo stack
                self._update_title()
                self._update_status(f"Opened: {os.path.basename(path)}")
            except Exception as e:
                messagebox.showerror("Open Error", f"Could not open file:\n{e}")

    def save_file(self):
        if self.filepath:
            return self._write_file(self.filepath)
        else:
            return self.save_as()

    def save_as(self):
        path = filedialog.asksaveasfilename(
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            defaultextension=".txt"
        )
        if path:
            return self._write_file(path)
        return False

    def _write_file(self, path):
        try:
            text = self.text.get("1.0", tk.END)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            self.filepath = path
            self._update_title()
            self._update_status(f"Saved: {os.path.basename(path)}")
            self.text.edit_modified(False) # reset modified flag
            return True
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save file:\n{e}")
            return False

    def _maybe_save(self):
        if self.text.edit_modified():
            answer = messagebox.askyesnocancel("Save", "You have unsaved changes. Save before continuing?")
            if answer is None: # Cancel
                return False
            if answer: # Yes
                return self.save_file()
            # No -> continue without saving
        return True

    def on_exit(self):
        if not self._maybe_save():
            return
        self.destroy()

    def select_all(self, event=None):
        self.text.tag_add("sel", "1.0", "end-1c")
        return "break"

    def show_about(self):
        messagebox.showinfo("About SimpleTextEditor", "SimpleTextEditor\nBuilt with tkinter\n\nFeatures: New/Open/Save/Undo/Redo/Cut/Copy/Paste")

    def _update_title(self):
        name = os.path.basename(self.filepath) if self.filepath else "Untitled"
        self.title(f"{name} - SimpleTextEditor")
        self._update_status(name)

    def _update_status(self, msg=None):
        file_display = os.path.basename(self.filepath) if self.filepath else "Untitled"
        if msg:
            self.status.config(text=f"{file_display} — {msg}")
        else:
            self.status.config(text=f"{file_display}")

    def _on_modified(self, event=None):
        # Called when text is modified. We use it to refresh title/modified indicator.
        if self.text.edit_modified():
            name = os.path.basename(self.filepath) if self.filepath else "Untitled"
            self.title(f"*{name} - SimpleTextEditor")
        else:
            self._update_title()
        # reset the widget's modified flag handler (so event keeps firing later)
        self.text.edit_modified(self.text.edit_modified())

    def _update_cursor_status(self, event=None):
        # Optionally show row,col (not persistent) - small example:
        try:
            index = self.text.index(tk.INSERT)
            line, col = index.split(".")
            file_display = os.path.basename(self.filepath) if self.filepath else "Untitled"
            self.status.config(text=f"{file_display} — Ln {line}, Col {int(col)+1}")
        except Exception:
            pass

if __name__ == "__main__":
    app = SimpleTextEditor()
    app.mainloop()


