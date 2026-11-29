"""Interactive curses TUI for Whisper AI Queue."""

import curses
import os

from whisper_app.core.config import SUPPORTED_EXTENSIONS
from whisper_app.core.engine import QueueEngine

MODELS = ["large-v3-turbo", "large-v3", "medium", "small", "base", "tiny"]


class WhisperTUI:
    """Keyboard-driven terminal UI sharing QueueEngine."""

    def __init__(self, initial_paths=None):
        self.engine = QueueEngine()
        self.selected_idx = 0
        self.status_msg = "Ready"
        if initial_paths:
            expanded = self._expand_paths(initial_paths)
            if expanded:
                self.engine.add_files(expanded)

    @staticmethod
    def _expand_paths(paths):
        result = []
        for p in paths:
            p = os.path.expanduser(p.strip())
            if os.path.isdir(p):
                for root, _, files in os.walk(p):
                    for f in sorted(files):
                        if os.path.splitext(f)[1].lower() in SUPPORTED_EXTENSIONS:
                            result.append(os.path.join(root, f))
            elif os.path.isfile(p):
                result.append(p)
        return result

    def _prompt_input(self, stdscr, prompt_text):
        h, w = stdscr.getmaxyx()
        curses.echo()
        curses.curs_set(1)
        stdscr.attron(curses.A_REVERSE)
        stdscr.addstr(h - 1, 0, (" " * (w - 1)))
        stdscr.addstr(h - 1, 0, prompt_text[: w - 2])
        stdscr.attroff(curses.A_REVERSE)
        stdscr.refresh()
        raw = stdscr.getstr(h - 1, min(len(prompt_text), w - 2), 256)
        curses.noecho()
        curses.curs_set(0)
        return raw.decode("utf-8", errors="ignore").strip()

    def _draw(self, stdscr):
        stdscr.erase()
        h, w = stdscr.getmaxyx()
        snap = self.engine.get_snapshot()
        tasks = snap["tasks"]
        cfg = snap["config"]

        title = f" Whisper AI - PI (TUI) | Model: {cfg['model']} | Precision: {cfg['precision_mode']} | Diarize: {'ON' if cfg.get('diarize') else 'OFF'} | {'PAUSED' if snap['is_paused'] else 'RUNNING'} "
        stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(0, 0, title[: w - 1].ljust(w - 1))
        stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)

        header = f" {'FILE':<32} {'SIZE':>9} {'DUR':>7} {'PCT':>5} {'SPEED':>7} {'STATUS':<16}"
        stdscr.attron(curses.A_BOLD)
        stdscr.addstr(2, 0, header[: w - 1])
        stdscr.attroff(curses.A_BOLD)

        max_rows = max(4, h - 10)
        if tasks:
            self.selected_idx = max(0, min(self.selected_idx, len(tasks) - 1))
        else:
            self.selected_idx = 0

        for idx, task in enumerate(tasks[:max_rows]):
            y = 3 + idx
            if y >= h - 6:
                break
            fname = task["filename"][:31]
            line = f" {fname:<32} {task['size_str']:>9} {task['duration_str']:>7} {task['pct']:>4}% {task['speed']:>7} {task['status']:<16}"
            if idx == self.selected_idx:
                stdscr.attron(curses.A_REVERSE)
            stdscr.addstr(y, 0, line[: w - 1])
            if idx == self.selected_idx:
                stdscr.attroff(curses.A_REVERSE)

        if not tasks:
            stdscr.addstr(4, 2, "Queue is empty. Press [a] to add a file or folder.")

        # Live preview
        preview_top = max(5, h - 6)
        stdscr.addstr(preview_top, 0, ("─" * (w - 1)))
        stdscr.addstr(preview_top + 1, 0, " Live Preview:"[: w - 1], curses.A_BOLD)
        for i, pline in enumerate(snap["live_lines"][-2:]):
            if preview_top + 2 + i < h - 2:
                stdscr.addstr(preview_top + 2 + i, 1, pline[: w - 2])

        keys_help = " [a] Add  [p] Pause  [r] Retry  [x] Cancel  [c] Clear  [m] Model  [d] Diarize  [q] Quit "
        stdscr.attron(curses.A_REVERSE)
        stdscr.addstr(h - 2, 0, keys_help[: w - 1].ljust(w - 1))
        stdscr.attroff(curses.A_REVERSE)
        stdscr.addstr(h - 1, 0, f" {self.status_msg}"[: w - 1])
        stdscr.refresh()

    def run(self, stdscr):
        curses.curs_set(0)
        stdscr.timeout(500)
        if curses.has_colors():
            curses.start_color()
            curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)

        try:
            while True:
                self._draw(stdscr)
                ch = stdscr.getch()
                if ch == -1:
                    continue
                if ch in (ord("q"), ord("Q")):
                    break
                elif ch == curses.KEY_UP:
                    self.selected_idx = max(0, self.selected_idx - 1)
                elif ch == curses.KEY_DOWN:
                    self.selected_idx += 1
                elif ch in (ord("a"), ord("A")):
                    path = self._prompt_input(stdscr, "Path to audio/video file or folder: ")
                    expanded = self._expand_paths([path])
                    if expanded:
                        added = self.engine.add_files(expanded)
                        self.status_msg = f"Added {len(added)} file(s)"
                    else:
                        self.status_msg = "No supported media found at path"
                elif ch in (ord("p"), ord("P")):
                    paused = self.engine.toggle_pause()
                    self.status_msg = "Queue paused" if paused else "Queue resumed"
                elif ch in (ord("c"), ord("C")):
                    self.engine.clear_completed()
                    self.status_msg = "Cleared completed/canceled tasks"
                elif ch in (ord("m"), ord("M")):
                    cur = self.engine.config.get("model", "large-v3-turbo")
                    nxt = MODELS[(MODELS.index(cur) + 1) % len(MODELS)] if cur in MODELS else MODELS[0]
                    self.engine.update_config({"model": nxt})
                    self.status_msg = f"Model set to {nxt}"
                elif ch in (ord("d"), ord("D")):
                    cur = bool(self.engine.config.get("diarize", False))
                    self.engine.update_config({"diarize": not cur})
                    self.status_msg = f"Diarization {'ON' if not cur else 'OFF'}"
                elif ch in (ord("x"), ord("X"), ord("r"), ord("R")):
                    tasks = self.engine.get_snapshot()["tasks"]
                    if tasks and 0 <= self.selected_idx < len(tasks):
                        tid = tasks[self.selected_idx]["id"]
                        if ch in (ord("x"), ord("X")):
                            self.engine.cancel_task(tid)
                            self.status_msg = "Cancel requested"
                        else:
                            self.engine.retry_task(tid)
                            self.status_msg = "Task queued for retry"
        finally:
            self.engine.stop()


def main(initial_paths=None):
    tui = WhisperTUI(initial_paths=initial_paths)
    curses.wrapper(tui.run)
