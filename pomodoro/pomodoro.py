#!/usr/bin/env python3
"""ポモドーロタイマー — ターミナル集中タイマー、作業ログ付き"""

import time
import sys
import os
import json
import threading
import select
import tty
import termios
from datetime import datetime, date
from pathlib import Path

RED     = "\033[91m"
GREEN   = "\033[92m"
YELLOW  = "\033[93m"
BLUE    = "\033[94m"
CYAN    = "\033[96m"
BOLD    = "\033[1m"
DIM     = "\033[2m"
RESET   = "\033[0m"

LOG_FILE       = Path.home() / ".pomodoro_log.json"
WORK_MIN       = 25
SHORT_BREAK    = 5
LONG_BREAK     = 15
CYCLE          = 4  # ポモドーロ何回ごとに長い休憩


# ── ログ管理 ────────────────────────────────────────────

def load_log():
    if LOG_FILE.exists():
        try:
            with open(LOG_FILE) as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_session(kind, minutes, completed):
    log = load_log()
    log.append({
        "date":      date.today().isoformat(),
        "time":      datetime.now().strftime("%H:%M"),
        "type":      kind,
        "minutes":   minutes,
        "completed": completed,
    })
    try:
        with open(LOG_FILE, "w") as f:
            json.dump(log, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def today_stats():
    today = date.today().isoformat()
    done  = [s for s in load_log()
             if s["date"] == today and s["type"] == "work" and s["completed"]]
    return len(done), len(done) * WORK_MIN


# ── 表示ユーティリティ ──────────────────────────────────

def progress_bar(elapsed, total, width=34):
    pct    = min(elapsed / total, 1.0)
    filled = int(width * pct)
    return "█" * filled + "░" * (width - filled)


def fmt(secs):
    secs = max(0, int(secs))
    return f"{secs // 60:02d}:{secs % 60:02d}"


def time_label(minutes):
    h, m = divmod(minutes, 60)
    return f"{h}時間{m}分" if h else f"{m}分"


def clear_line():
    sys.stdout.write("\r\033[K")
    sys.stdout.flush()


def print_header(pomodoro_n):
    count, total_min = today_stats()
    os.system("clear")
    print(f"\n  {RED}🍅{RESET}  {BOLD}ポモドーロタイマー{RESET}")
    print(f"  {'─' * 40}")
    if count:
        print(f"  {CYAN}今日:{RESET} {BOLD}{count}ポモドーロ完了  ({time_label(total_min)}集中済み){RESET}")
    else:
        print(f"  {DIM}今日はまだ記録がありません{RESET}")
    print(f"  {'─' * 40}\n")


def print_inline_stats():
    count, total_min = today_stats()
    if count:
        print(f"  {CYAN}今日の合計:{RESET} {BOLD}{count}ポモドーロ  /  {time_label(total_min)}{RESET}\n")


# ── タイマー本体 ────────────────────────────────────────

def run_phase(label, color, total_sec):
    """
    ライブカウントダウンを表示。
    戻り値: (completed: bool, quit_requested: bool)
    """
    stop      = threading.Event()
    skip_flag = threading.Event()
    quit_flag = threading.Event()

    # 入力スレッド：Enter でスキップ、q+Enter で終了
    def _listen():
        try:
            while not stop.is_set():
                r, _, _ = select.select([sys.stdin], [], [], 0.2)
                if r:
                    line = sys.stdin.readline().strip().lower()
                    if line == "q":
                        quit_flag.set()
                    skip_flag.set()
                    stop.set()
                    return
        except Exception:
            pass

    listener = threading.Thread(target=_listen, daemon=True)
    listener.start()

    print(f"  {color}{BOLD}{label}{RESET}")
    print(f"  {DIM}[Enter] スキップ  |  [q + Enter] 終了{RESET}\n")

    start = time.monotonic()
    while not stop.is_set():
        elapsed   = time.monotonic() - start
        remaining = total_sec - elapsed
        if remaining <= 0:
            break
        b = progress_bar(elapsed, total_sec)
        sys.stdout.write(f"\r  {color}{b}{RESET}  {BOLD}{fmt(remaining)}{RESET}   ")
        sys.stdout.flush()
        time.sleep(0.25)

    stop.set()
    clear_line()

    elapsed   = time.monotonic() - start
    completed = not quit_flag.is_set() and elapsed >= total_sec - 1.0
    return completed, quit_flag.is_set()


def ask_continue(msg):
    """Enter で続行、q+Enter で終了。Falseを返したら終了。"""
    sys.stdout.write(f"  {YELLOW}{msg}{RESET}  ")
    sys.stdout.flush()
    try:
        ans = input().strip().lower()
        return ans != "q"
    except (EOFError, KeyboardInterrupt):
        return False


# ── メインループ ────────────────────────────────────────

def main():
    print_header(0)

    pomodoro_n = 0
    try:
        while True:
            pomodoro_n += 1
            print(f"  {YELLOW}▶  第 {pomodoro_n} ポモドーロ  —  {WORK_MIN}分集中{RESET}\n")

            completed, quit_req = run_phase(
                f"集中タイム  ({WORK_MIN}分)", GREEN, WORK_MIN * 60
            )
            save_session("work", WORK_MIN, completed)

            if quit_req:
                break
            if completed:
                print(f"  {GREEN}{BOLD}✓ お疲れ様でした！{RESET}\n")
            else:
                print(f"  {YELLOW}スキップしました{RESET}\n")

            print_inline_stats()

            # 長い/短い休憩を選択
            is_long     = (pomodoro_n % CYCLE == 0)
            brk_min     = LONG_BREAK  if is_long else SHORT_BREAK
            brk_label   = f"長い休憩 ({brk_min}分)" if is_long else f"短い休憩 ({brk_min}分)"
            brk_color   = BLUE        if is_long else CYAN

            if not ask_continue(f"[Enter] {brk_label}を開始  |  [q + Enter] 終了"):
                break

            print()
            completed, quit_req = run_phase(brk_label, brk_color, brk_min * 60)
            save_session("break", brk_min, completed)

            if quit_req:
                break
            if completed:
                print(f"  {CYAN}✓ 休憩終了！{RESET}\n")
            else:
                print(f"  {YELLOW}休憩スキップ{RESET}\n")

            if not ask_continue("[Enter] 次のポモドーロへ  |  [q + Enter] 終了"):
                break

            print()

    except KeyboardInterrupt:
        pass

    # 終了サマリー
    count, total_min = today_stats()
    print(f"\n  {'─' * 40}")
    if count:
        print(f"  {BOLD}今日の合計: {count}ポモドーロ  /  {time_label(total_min)}の集中{RESET}")
    print(f"  お疲れ様でした！ {RED}🍅{RESET}\n")


# ── 統計表示モード ──────────────────────────────────────

def show_stats_only():
    count, total_min = today_stats()
    log   = load_log()
    today = date.today().isoformat()

    print(f"\n  {RED}🍅{RESET}  {BOLD}ポモドーロ統計{RESET}")
    print(f"  {'─' * 40}")

    if count == 0:
        print(f"  {DIM}今日はまだ記録がありません{RESET}")
    else:
        print(f"  {CYAN}今日:{RESET} {BOLD}{count}ポモドーロ  /  {time_label(total_min)}{RESET}")

    # 過去7日分
    all_work = [s for s in log if s["type"] == "work" and s["completed"]]
    dates_seen = sorted({s["date"] for s in all_work}, reverse=True)[:7]
    if len(dates_seen) > 1:
        print(f"\n  {DIM}過去7日間:{RESET}")
        for d in dates_seen:
            n = len([s for s in all_work if s["date"] == d])
            bar_w = "■" * n
            print(f"    {d}  {CYAN}{bar_w}{RESET} {n}回")

    print(f"  {'─' * 40}\n")


if __name__ == "__main__":
    if "--stats" in sys.argv or "-s" in sys.argv:
        show_stats_only()
    else:
        main()
