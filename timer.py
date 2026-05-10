#!/usr/bin/env python3
"""
Focus Timer — a terminal Pomodoro timer.
Controls: press Enter to pause/resume, Ctrl+C to skip phase or quit.
"""

import time
import sys
import os
import threading
import select

# ── ANSI colors ────────────────────────────────────────────────────────────────
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RESET  = "\033[0m"

# ── Config (minutes) ──────────────────────────────────────────────────────────
WORK_MINUTES  = 25
SHORT_BREAK   = 5
LONG_BREAK    = 15
LONG_EVERY    = 4   # long break after every N sessions

# ── State ─────────────────────────────────────────────────────────────────────
sessions_done = 0
paused        = False
skip_flag     = False

def clear_line():
    sys.stdout.write("\r\033[K")
    sys.stdout.flush()

def hide_cursor():
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()

def show_cursor():
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()

def ding():
    # Terminal bell — works in most terminals
    sys.stdout.write("\a")
    sys.stdout.flush()

def progress_bar(elapsed, total, width=40):
    filled = int(width * elapsed / total)
    bar    = "█" * filled + "░" * (width - filled)
    pct    = int(100 * elapsed / total)
    return f"[{bar}] {pct:3d}%"

def fmt_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"

def print_status(phase, color, elapsed, total, remaining):
    phase_label = f"{color}{BOLD}{phase:<12}{RESET}"
    bar         = progress_bar(elapsed, total)
    time_left   = f"{color}{fmt_time(remaining)}{RESET} remaining"
    pause_hint  = f"  {DIM}[paused]{RESET}" if paused else ""
    clear_line()
    sys.stdout.write(f"  {phase_label}  {bar}  {time_left}{pause_hint}")
    sys.stdout.flush()

def header():
    os.system("clear")
    print(f"\n  {BOLD}{CYAN}✦ Focus Timer{RESET}  {DIM}Pomodoro · {WORK_MINUTES}/{SHORT_BREAK}/{LONG_BREAK} min{RESET}")
    print(f"  {DIM}Enter = pause/resume  ·  Ctrl+C = skip / quit{RESET}\n")

def session_summary():
    long_due = sessions_done > 0 and sessions_done % LONG_EVERY == 0
    if sessions_done == 1:
        label = "1 session done"
    else:
        label = f"{sessions_done} sessions done"
    tag = f"  {YELLOW}→ long break next!{RESET}" if long_due else ""
    print(f"\n  {DIM}────────────────────────────────────────{RESET}")
    print(f"  {GREEN}{BOLD}{label}{RESET}{tag}")
    print(f"  {DIM}────────────────────────────────────────{RESET}\n")

def watch_enter():
    """Background thread: toggle pause on Enter key."""
    global paused
    while True:
        try:
            input()
            paused = not paused
        except EOFError:
            break

def run_phase(label, color, minutes):
    global paused, skip_flag
    skip_flag = False
    total   = minutes * 60
    elapsed = 0.0
    tick    = 0.1

    while elapsed < total:
        if skip_flag:
            skip_flag = False
            break
        if not paused:
            print_status(label, color, elapsed, total, total - elapsed)
            elapsed += tick
        time.sleep(tick)

    clear_line()

def main():
    global sessions_done, paused, skip_flag

    hide_cursor()
    header()

    # Start Enter-key listener
    t = threading.Thread(target=watch_enter, daemon=True)
    t.start()

    try:
        while True:
            # ── Work phase ────────────────────────────────────────────────────
            print(f"  {GREEN}▶  Work phase starting…{RESET}")
            time.sleep(0.6)
            try:
                run_phase("Work", GREEN, WORK_MINUTES)
            except KeyboardInterrupt:
                clear_line()
                print(f"  {YELLOW}⏭  Work phase skipped.{RESET}")
                time.sleep(0.8)

            ding()
            sessions_done += 1
            session_summary()

            # ── Break phase ───────────────────────────────────────────────────
            if sessions_done % LONG_EVERY == 0:
                break_len   = LONG_BREAK
                break_label = "Long Break"
                break_color = CYAN
            else:
                break_len   = SHORT_BREAK
                break_label = "Break"
                break_color = YELLOW

            print(f"  {break_color}☕  {break_label} starting…{RESET}")
            time.sleep(0.6)
            try:
                run_phase(break_label, break_color, break_len)
            except KeyboardInterrupt:
                clear_line()
                print(f"  {YELLOW}⏭  Break skipped.{RESET}")
                time.sleep(0.8)

            ding()
            header()

    except KeyboardInterrupt:
        # Second Ctrl+C at the top level → quit
        clear_line()
        print(f"\n  {BOLD}Goodbye!{RESET}  Sessions completed today: {GREEN}{BOLD}{sessions_done}{RESET}\n")
    finally:
        show_cursor()

if __name__ == "__main__":
    main()
