# AI Comparison Tool — Part 3: Past vs Present
# This script presents a side-by-side GUI that lets you send the same
# message to both ELIZA and a modern LLM simultaneously. The left panel
# shows ELIZA's rule-based replies; the right panel shows the LLM's
# generated responses. The difference in quality and flexibility is
# immediately apparent.

import threading
import tkinter as tk
from tkinter import scrolledtext

# Import the response functions from the other modules.
from eliza import ask_eliza
from LLM import ask_llm


# ---------------------------------------------------------------------------
# Colour palette — all defined in one place so it is easy to tweak.
# ---------------------------------------------------------------------------
DARK_BG      = "#0f172a"   # main window background
PANEL_BG     = "#1e293b"   # individual chat panel background
CHAT_BG      = "#0b1220"   # scrollable text area background
TEXT_FG      = "#e2e8f0"   # regular chat text
MUTED_FG     = "#cbd5e1"   # subtitle / label text
BTN_SEND     = "#2563eb"   # "Compare" button
BTN_SEND_HOV = "#1d4ed8"
BTN_CLEAR    = "#475569"   # "Clear" button
BTN_CLEAR_HOV = "#334155"


class ComparisonApp:
    """
    Main application window.  Builds a two-panel chat interface that
    queries ELIZA and the LLM in parallel for any message the user types.
    """

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Past vs Present AI — ELIZA vs LLM")
        self.root.geometry("1200x700")
        self.root.configure(bg=DARK_BG)
        self._build_layout()

    # ------------------------------------------------------------------
    # UI Construction
    # ------------------------------------------------------------------

    def _build_layout(self):
        """Construct every widget and arrange them in the window."""

        # --- Header ---
        tk.Label(
            self.root,
            text="AI Comparison Lab: ELIZA vs LLM",
            font=("Segoe UI", 22, "bold"),
            fg="white",
            bg=DARK_BG
        ).pack(pady=(15, 4))

        tk.Label(
            self.root,
            text="Send the same message to rule-based AI and a modern language model",
            font=("Segoe UI", 11),
            fg=MUTED_FG,
            bg=DARK_BG
        ).pack(pady=(0, 14))

        # --- Two chat panels sitting side by side ---
        panels_row = tk.Frame(self.root, bg=DARK_BG)
        panels_row.pack(fill="both", expand=True, padx=20, pady=8)

        self.eliza_log = self._make_chat_panel(panels_row, "ELIZA  (Past AI — 1960s)", side="left")
        self.llm_log   = self._make_chat_panel(panels_row, "LLM  (Present AI — 2020s)", side="right")

        # Seed each panel with a welcome line
        self._append(self.eliza_log, "ELIZA is ready. Say hello!\n")
        self._append(self.llm_log,   "LLM is loaded and ready.\n")

        # --- Input row at the bottom ---
        input_row = tk.Frame(self.root, bg=DARK_BG)
        input_row.pack(fill="x", padx=20, pady=(0, 18))

        tk.Label(
            input_row,
            text="Your message:",
            font=("Segoe UI", 10),
            fg=MUTED_FG,
            bg=DARK_BG
        ).pack(anchor="w", pady=(0, 4))

        self.message_entry = tk.Entry(
            input_row,
            font=("Segoe UI", 13),
            bg=PANEL_BG,
            fg="white",
            insertbackground="white",
            relief="flat"
        )
        self.message_entry.pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 10))
        self.message_entry.bind("<Return>", self._on_send)
        self.message_entry.focus_set()  # auto-focus so typing works immediately

        self._make_button(input_row, "Compare",  BTN_SEND,  BTN_SEND_HOV,  self._on_send)
        self._make_button(input_row, "Clear All", BTN_CLEAR, BTN_CLEAR_HOV, self._on_clear)

    def _make_chat_panel(self, parent: tk.Frame, title: str, side: str) -> scrolledtext.ScrolledText:
        """Create one labelled scrollable chat area and return the text widget."""
        frame = tk.Frame(parent, bg=PANEL_BG)
        frame.pack(side=side, fill="both", expand=True, padx=(0 if side == "right" else 0, 10 if side == "left" else 0))

        tk.Label(
            frame,
            text=title,
            font=("Segoe UI", 15, "bold"),
            fg="#f8fafc",
            bg=PANEL_BG
        ).pack(pady=10)

        log = scrolledtext.ScrolledText(
            frame,
            wrap=tk.WORD,
            font=("Consolas", 11),
            bg=CHAT_BG,
            fg=TEXT_FG,
            insertbackground="white",
            relief="flat",
            padx=10,
            pady=10,
            state="disabled"
        )
        log.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        return log

    def _make_button(self, parent, label, bg, hover_bg, command):
        """Helper that builds a flat-styled button."""
        btn = tk.Button(
            parent,
            text=label,
            font=("Segoe UI", 12, "bold"),
            bg=bg,
            fg="white",
            activebackground=hover_bg,
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=10,
            command=command
        )
        btn.pack(side="left", padx=(0, 8))
        return btn

    # ------------------------------------------------------------------
    # Event Handlers
    # ------------------------------------------------------------------

    def _on_send(self, event=None):
        """Called when the user hits Enter or clicks 'Compare'."""
        message = self.message_entry.get().strip()
        if not message:
            return

        self.message_entry.delete(0, tk.END)

        # Show the user's message in both panels immediately.
        self._append(self.eliza_log, f"You:   {message}")
        self._append(self.llm_log,   f"You:   {message}")

        # ELIZA replies instantly — no threading needed.
        eliza_reply = ask_eliza(message)
        self._append(self.eliza_log, f"ELIZA: {eliza_reply}")

        # The LLM can take a few seconds, so run it on a background thread
        # to keep the GUI responsive.
        self._append(self.llm_log, "LLM:   Generating response…")
        threading.Thread(
            target=self._run_llm_in_background,
            args=(message,),
            daemon=True
        ).start()

    def _on_clear(self):
        """Reset both chat panels to their initial state."""
        self._reset_panel(self.eliza_log, "ELIZA is ready. Say hello!\n")
        self._reset_panel(self.llm_log,   "LLM is loaded and ready.\n")

    # ------------------------------------------------------------------
    # LLM Background Thread Helpers
    # ------------------------------------------------------------------

    def _run_llm_in_background(self, message: str):
        """Fetch the LLM response off the main thread, then schedule the UI update."""
        try:
            reply = ask_llm(message)
        except Exception as exc:
            reply = f"[Error — {exc}]"

        # tkinter is not thread-safe; use .after() to update from the main thread.
        self.root.after(0, self._replace_thinking_placeholder, reply)

    def _replace_thinking_placeholder(self, reply: str):
        """Swap the 'Generating response…' placeholder with the real reply."""
        self.llm_log.config(state="normal")
        current = self.llm_log.get("1.0", tk.END).rstrip()

        placeholder = "LLM:   Generating response…"
        if current.endswith(placeholder):
            current = current[: -len(placeholder)].rstrip()

        self.llm_log.delete("1.0", tk.END)
        self.llm_log.insert(tk.END, current + "\n\n")
        self.llm_log.insert(tk.END, f"LLM:   {reply}\n\n")
        self.llm_log.see(tk.END)
        self.llm_log.config(state="disabled")

    # ------------------------------------------------------------------
    # Utility Methods
    # ------------------------------------------------------------------

    def _append(self, widget: scrolledtext.ScrolledText, text: str):
        """Append a line of text to a chat panel and scroll to the bottom."""
        widget.config(state="normal")
        widget.insert(tk.END, text + "\n\n")
        widget.see(tk.END)
        widget.config(state="disabled")

    def _reset_panel(self, widget: scrolledtext.ScrolledText, starter: str):
        """Clear a chat panel and insert the starter message."""
        widget.config(state="normal")
        widget.delete("1.0", tk.END)
        widget.insert(tk.END, starter)
        widget.config(state="disabled")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = ComparisonApp(root)
    root.mainloop()
