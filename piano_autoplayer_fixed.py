import sys
import os
import time
import re
import math
import random
import ctypes
from ctypes import wintypes
import threading
import json
import html
from concurrent.futures import ThreadPoolExecutor
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
from bs4 import BeautifulSoup

# =============================================================
# PLATFORM CHECK & SYSTEM HELPERS
# =============================================================

if os.name != "nt":
    raise SystemExit("This tool requires Windows (DirectInput SendInput API).")


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


def get_app_data_dir():
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    path = os.path.join(base, "RobloxPianoAutoplayer")
    os.makedirs(path, exist_ok=True)
    return path


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def format_duration(seconds: float) -> str:
    seconds = max(0, int(round(seconds)))
    m, s = divmod(seconds, 60)
    return f"{m:02d}:{s:02d}"


def atomic_write_json(path: str, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    os.replace(tmp, path)


def normalize_key(text: str) -> str:
    return re.sub(r"[\s\W]", "", text.lower())


def condense_text(text: str) -> str:
    return re.sub(r"[\s\W_]", "", text.lower())


user32 = ctypes.windll.user32

# Global Virtual-Key Codes
VK_SHIFT = 0x10
VK_ALT = 0x12
VK_TAB = 0x09
VK_F6 = 0x75   # Play / Stop
VK_F7 = 0x76   # Pause / Resume
VK_F8 = 0x77   # Emergency Stop
VK_F9 = 0x78   # Slower
VK_F10 = 0x79  # Faster

# Unique magic key color for transparent bubble corners on Windows
BUBBLE_TRANS_KEY = "#02FE03"

# =============================================================
# SETTINGS & THEMES
# =============================================================

ALL_PROVIDERS = ("playpianosheets", "vpsheet", "virtualpiano")
PROVIDER_LABELS = {
    "playpianosheets": "PlayPianoSheets",
    "vpsheet": "VPSheet",
    "virtualpiano": "VirtualPiano",
}

DEFAULT_SETTINGS = {
    "unrestricted_resize": False,
    "providers": {
        "playpianosheets": True,
        "vpsheet": True,
        "virtualpiano": True,
    },
    "theme": "Obsidian (Default)",
    "enable_core_github_index": True,
    "enable_improved_index": False,
    "custom_index_urls": [],
    "hide_startup_popup": False,
}

THEMES = {
    "Obsidian (Default)": {
        "bg": "#0A0A0C",
        "card": "#121216",
        "input_bg": "#14141A",
        "list_bg": "#121218",
        "fg": "#E1E1E6",
        "muted": "#A0A0B0",
        "border": "#2A2A35",
        "btn_bg": "#181820",
        "btn_fg": "#FFFFFF",
        "btn_active_bg": "#FFFFFF",
        "btn_active_fg": "#000000",
        "btn_disabled_bg": "#101014",
        "btn_disabled_fg": "#444450",
        "action_bg": "#FFFFFF",
        "action_fg": "#000000",
        "action_active_bg": "#D0D0D0",
        "sel_bg": "#FFFFFF",
        "sel_fg": "#000000",
        "accent": "#38BDF8",
        "ok": "#34D399",
        "warn": "#FF9F0A",
        "danger": "#FF3B30",
        "trough": "#16161D",
        "scroll_bg": "#101014",
        "scroll_trough": "#0A0A0C",
        "scroll_active": "#FFFFFF",
        "white_key": "#24242E",
        "white_key_outline": "#0E0E12",
        "black_key": "#0A0A0D",
        "black_key_outline": "#1F1F28",
        "active_white": "#FFFFFF",
        "active_black": "#38BDF8",
        "highlight_bg": "#FFFFFF",
        "highlight_fg": "#000000",
    },
    "Midnight Blue": {
        "bg": "#080D1A",
        "card": "#10192D",
        "input_bg": "#131F38",
        "list_bg": "#0D1526",
        "fg": "#E6EEFF",
        "muted": "#8FA6CE",
        "border": "#263B63",
        "btn_bg": "#162442",
        "btn_fg": "#E6EEFF",
        "btn_active_bg": "#60A5FA",
        "btn_active_fg": "#080D1A",
        "btn_disabled_bg": "#0B1222",
        "btn_disabled_fg": "#445473",
        "action_bg": "#60A5FA",
        "action_fg": "#080D1A",
        "action_active_bg": "#93C5FD",
        "sel_bg": "#60A5FA",
        "sel_fg": "#080D1A",
        "accent": "#38BDF8",
        "ok": "#34D399",
        "warn": "#FBBF24",
        "danger": "#FB7185",
        "trough": "#13203A",
        "scroll_bg": "#12203A",
        "scroll_trough": "#080D1A",
        "scroll_active": "#60A5FA",
        "white_key": "#213252",
        "white_key_outline": "#0A101E",
        "black_key": "#070C17",
        "black_key_outline": "#1B2A48",
        "active_white": "#93C5FD",
        "active_black": "#38BDF8",
        "highlight_bg": "#60A5FA",
        "highlight_fg": "#080D1A",
    },
    "Emerald Matrix": {
        "bg": "#07110C",
        "card": "#0E1E16",
        "input_bg": "#11241B",
        "list_bg": "#0B1812",
        "fg": "#D1FAE5",
        "muted": "#75B093",
        "border": "#244D39",
        "btn_bg": "#132A1F",
        "btn_fg": "#D1FAE5",
        "btn_active_bg": "#10B981",
        "btn_active_fg": "#05110B",
        "btn_disabled_bg": "#09150F",
        "btn_disabled_fg": "#3B5E4D",
        "action_bg": "#10B981",
        "action_fg": "#05110B",
        "action_active_bg": "#34D399",
        "sel_bg": "#10B981",
        "sel_fg": "#05110B",
        "accent": "#34D399",
        "ok": "#6EE7B7",
        "warn": "#FBBF24",
        "danger": "#F87171",
        "trough": "#12281E",
        "scroll_bg": "#12281E",
        "scroll_trough": "#07110C",
        "scroll_active": "#10B981",
        "white_key": "#1D3A2B",
        "white_key_outline": "#08140E",
        "black_key": "#060F0A",
        "black_key_outline": "#183325",
        "active_white": "#34D399",
        "active_black": "#A7F3D0",
        "highlight_bg": "#10B981",
        "highlight_fg": "#05110B",
    },
    "Amethyst": {
        "bg": "#0E0916",
        "card": "#181024",
        "input_bg": "#1E142E",
        "list_bg": "#140D1F",
        "fg": "#F3E8FF",
        "muted": "#B094D4",
        "border": "#3B2759",
        "btn_bg": "#231736",
        "btn_fg": "#F3E8FF",
        "btn_active_bg": "#C084FC",
        "btn_active_fg": "#10081A",
        "btn_disabled_bg": "#120B1C",
        "btn_disabled_fg": "#533F6E",
        "action_bg": "#C084FC",
        "action_fg": "#10081A",
        "action_active_bg": "#D8B4FE",
        "sel_bg": "#C084FC",
        "sel_fg": "#10081A",
        "accent": "#E879F9",
        "ok": "#34D399",
        "warn": "#FBBF24",
        "danger": "#FB7185",
        "trough": "#211534",
        "scroll_bg": "#211534",
        "scroll_trough": "#0E0916",
        "scroll_active": "#C084FC",
        "white_key": "#31204A",
        "white_key_outline": "#110A1C",
        "black_key": "#0B0712",
        "black_key_outline": "#291A3F",
        "active_white": "#D8B4FE",
        "active_black": "#F0ABFC",
        "highlight_bg": "#C084FC",
        "highlight_fg": "#10081A",
    },
    "Crimson Noir": {
        "bg": "#0E090B",
        "card": "#191014",
        "input_bg": "#201419",
        "list_bg": "#150D10",
        "fg": "#FFE4E6",
        "muted": "#C98D96",
        "border": "#482630",
        "btn_bg": "#26161C",
        "btn_fg": "#FFE4E6",
        "btn_active_bg": "#F43F5E",
        "btn_active_fg": "#FFFFFF",
        "btn_disabled_bg": "#120B0E",
        "btn_disabled_fg": "#5E3942",
        "action_bg": "#F43F5E",
        "action_fg": "#FFFFFF",
        "action_active_bg": "#FB7185",
        "sel_bg": "#F43F5E",
        "sel_fg": "#FFFFFF",
        "accent": "#FB7185",
        "ok": "#34D399",
        "warn": "#F59E0B",
        "danger": "#FF453A",
        "trough": "#24151B",
        "scroll_bg": "#24151B",
        "scroll_trough": "#0E090B",
        "scroll_active": "#F43F5E",
        "white_key": "#382129",
        "white_key_outline": "#120A0D",
        "black_key": "#0A0608",
        "black_key_outline": "#2D1A21",
        "active_white": "#FDA4AF",
        "active_black": "#F43F5E",
        "highlight_bg": "#F43F5E",
        "highlight_fg": "#FFFFFF",
    },
    "Light Studio": {
        "bg": "#F3F4F6",
        "card": "#FFFFFF",
        "input_bg": "#FFFFFF",
        "list_bg": "#FFFFFF",
        "fg": "#111827",
        "muted": "#6B7280",
        "border": "#CBD5E1",
        "btn_bg": "#E5E7EB",
        "btn_fg": "#111827",
        "btn_active_bg": "#111827",
        "btn_active_fg": "#FFFFFF",
        "btn_disabled_bg": "#F3F4F6",
        "btn_disabled_fg": "#9CA3AF",
        "action_bg": "#111827",
        "action_fg": "#FFFFFF",
        "action_active_bg": "#374151",
        "sel_bg": "#2563EB",
        "sel_fg": "#FFFFFF",
        "accent": "#2563EB",
        "ok": "#059669",
        "warn": "#D97706",
        "danger": "#DC2626",
        "trough": "#E5E7EB",
        "scroll_bg": "#D1D5DB",
        "scroll_trough": "#F3F4F6",
        "scroll_active": "#6B7280",
        "white_key": "#FFFFFF",
        "white_key_outline": "#CBD5E1",
        "black_key": "#1F2937",
        "black_key_outline": "#111827",
        "active_white": "#93C5FD",
        "active_black": "#2563EB",
        "highlight_bg": "#2563EB",
        "highlight_fg": "#FFFFFF",
    },
}


class SettingsManager:
    def __init__(self):
        self.path = os.path.join(get_app_data_dir(), "settings.json")
        self.data = self._load()

    @staticmethod
    def _deep_copy_defaults():
        return json.loads(json.dumps(DEFAULT_SETTINGS))

    def _load(self):
        cfg = self._deep_copy_defaults()
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    for k, v in loaded.items():
                        if k == "providers" and isinstance(v, dict):
                            for p in ALL_PROVIDERS:
                                if p in v:
                                    cfg["providers"][p] = bool(v[p])
                        elif k in cfg:
                            cfg[k] = v
        except Exception:
            pass

        if not any(cfg["providers"].get(p, False) for p in ALL_PROVIDERS):
            cfg["providers"] = dict(DEFAULT_SETTINGS["providers"])

        if cfg["theme"] not in THEMES:
            cfg["theme"] = "Obsidian (Default)"

        if not isinstance(cfg.get("custom_index_urls"), list):
            cfg["custom_index_urls"] = []

        return cfg

    def save(self):
        try:
            atomic_write_json(self.path, self.data)
        except Exception as e:
            print(f"Failed to save settings: {e}")

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value, autosave=True):
        self.data[key] = value
        if autosave:
            self.save()

    def enabled_providers(self) -> set:
        provs = self.data.get("providers", {})
        enabled = {p for p in ALL_PROVIDERS if provs.get(p, True)}
        return enabled if enabled else set(ALL_PROVIDERS)

    def get_theme(self) -> dict:
        return THEMES.get(self.data.get("theme"), THEMES["Obsidian (Default)"])


# =============================================================
# EXACT 61-KEY VIRTUALPIANO CHROMATIC LAYOUT (C2 .. C7)
# =============================================================

PIANO_KEY_MAP = "1!2@34$5%6^78*9(0qQwWeErtTyYuiIoOpPasSdDfgGhHjJklLzZxcCvVbBnm"
PIANO_KEY_SET = set(PIANO_KEY_MAP)
KEY_TO_INDEX = {c: i for i, c in enumerate(PIANO_KEY_MAP)}
BLACK_SEMITONES = {1, 3, 6, 8, 10}
NOTE_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")


def key_index_to_note_name(idx: int) -> str:
    octave = 2 + (idx // 12)
    return f"{NOTE_NAMES[idx % 12]}{octave}"


CHAR_TO_VK = {
    '1': (0x31, False), '!': (0x31, True),
    '2': (0x32, False), '@': (0x32, True),
    '3': (0x33, False),
    '4': (0x34, False), '$': (0x34, True),
    '5': (0x35, False), '%': (0x35, True),
    '6': (0x36, False), '^': (0x36, True),
    '7': (0x37, False),
    '8': (0x38, False), '*': (0x38, True),
    '9': (0x39, False), '(': (0x39, True),
    '0': (0x30, False),
}

for _cc in range(ord('a'), ord('z') + 1):
    _cl = chr(_cc)
    _vk = 0x41 + (_cc - ord('a'))
    CHAR_TO_VK[_cl] = (_vk, False)
    CHAR_TO_VK[_cl.upper()] = (_vk, True)

SECTION_HEADER_RE = re.compile(
    r"\[(?:intro|outro|verse|chorus|pre-?chorus|bridge|hook|interlude|solo|ending|repeat|part|instrumental)[^\]]*\]",
    re.IGNORECASE,
)

METADATA_LINE_RE = re.compile(
    r"(?im)^(?:tempo|bpm|title|artist|key|transpose|arranged|author|note|//)\s*[:\-].*$"
)

BPM_HINT_RE = re.compile(
    r"(?:bpm\s*[:=\-]?\s*(\d{2,3})|(\d{2,3})\s*bpm|tempo\s*[:=\-]?\s*(\d{2,3}))",
    re.IGNORECASE,
)

# =============================================================
# HARDWARE DIRECTINPUT KEYBOARD DRIVER
# =============================================================

PUL = ctypes.POINTER(ctypes.c_ulong)


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.c_ushort),
        ("wScan", ctypes.c_ushort),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", PUL),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", ctypes.c_ulong),
        ("wParamL", ctypes.c_ushort),
        ("wParamH", ctypes.c_ushort),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_long),
        ("dy", ctypes.c_long),
        ("mouseData", ctypes.c_ulong),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", PUL),
    ]


class INPUT_I(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_ulong),
        ("ii", INPUT_I),
    ]


INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_SCANCODE = 0x0008


class DirectInputKeyboardDriver:
    def __init__(self):
        self._held_vks = set()
        self._shift_held = False
        self._lock = threading.Lock()

    @staticmethod
    def _send_scancode(vk_code: int, is_keyup: bool):
        scan_code = user32.MapVirtualKeyW(vk_code, 0)
        flags = KEYEVENTF_SCANCODE | (KEYEVENTF_KEYUP if is_keyup else 0)
        extra = ctypes.c_ulong(0)
        ii_ = INPUT_I()
        ii_.ki = KEYBDINPUT(0, scan_code, flags, 0, ctypes.pointer(extra))
        x = INPUT(ctypes.c_ulong(INPUT_KEYBOARD), ii_)
        user32.SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))

    def _set_shift(self, down: bool):
        if down != self._shift_held:
            self._send_scancode(VK_SHIFT, not down)
            self._shift_held = down
            time.sleep(0.003)

    def _key_down(self, vk: int):
        self._send_scancode(vk, False)
        self._held_vks.add(vk)

    def _key_up(self, vk: int):
        if vk in self._held_vks:
            self._send_scancode(vk, True)
            self._held_vks.discard(vk)

    def release_all(self):
        with self._lock:
            for vk in list(self._held_vks):
                self._send_scancode(vk, True)
            self._held_vks.clear()
            if self._shift_held:
                self._send_scancode(VK_SHIFT, True)
                self._shift_held = False

    def press_char(self, char: str, hold: float = 0.018):
        if char not in CHAR_TO_VK:
            return
        vk_code, needs_shift = CHAR_TO_VK[char]
        with self._lock:
            try:
                self._set_shift(needs_shift)
                self._key_down(vk_code)
                time.sleep(hold)
            finally:
                self._key_up(vk_code)
                if needs_shift:
                    self._set_shift(False)

    def press_chord(self, chars, hold: float = 0.025, roll: float = 0.003):
        unshifted, shifted, seen = [], [], set()
        for c in chars:
            if c in CHAR_TO_VK and c not in seen:
                seen.add(c)
                vk, needs_shift = CHAR_TO_VK[c]
                (shifted if needs_shift else unshifted).append(vk)

        if not unshifted and not shifted:
            return

        unshifted_set = set(unshifted)
        with self._lock:
            try:
                if unshifted:
                    self._set_shift(False)
                    for vk in unshifted:
                        self._key_down(vk)
                        if roll > 0:
                            time.sleep(roll)

                if shifted:
                    self._set_shift(True)
                    for vk in shifted:
                        if vk in unshifted_set:
                            self._key_up(vk)
                            time.sleep(0.002)
                        self._key_down(vk)
                        if roll > 0:
                            time.sleep(roll)

                time.sleep(hold)
            finally:
                for vk in shifted:
                    self._key_up(vk)
                self._set_shift(False)
                for vk in unshifted:
                    self._key_up(vk)


def focus_roblox_or_alt_tab(allow_alt_tab: bool = False) -> bool:
    exact_hwnd = None
    partial_hwnd = None

    def enum_cb(hwnd, _):
        nonlocal exact_hwnd, partial_hwnd
        if user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            if length > 0:
                buf = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buf, length + 1)
                title = buf.value.strip().lower()
                if title == "roblox":
                    exact_hwnd = hwnd
                    return False
                if "roblox" in title and "autoplayer" not in title and partial_hwnd is None:
                    partial_hwnd = hwnd
        return True

    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    user32.EnumWindows(WNDENUMPROC(enum_cb), 0)

    target = exact_hwnd or partial_hwnd
    if target:
        user32.ShowWindow(target, 9)  # SW_RESTORE
        user32.keybd_event(VK_ALT, 0, 0, 0)
        user32.SetForegroundWindow(target)
        user32.keybd_event(VK_ALT, 0, 2, 0)
        return True

    if allow_alt_tab:
        user32.keybd_event(VK_ALT, 0, 0, 0)
        user32.keybd_event(VK_TAB, 0, 0, 0)
        time.sleep(0.05)
        user32.keybd_event(VK_TAB, 0, 2, 0)
        user32.keybd_event(VK_ALT, 0, 2, 0)
    return False


# =============================================================
# TEXT / SHEET PARSING & UTILITIES
# =============================================================

def jaro_winkler_fast(s1: str, s2: str) -> float:
    if s1 == s2:
        return 1.0
    len1, len2 = len(s1), len(s2)
    if len1 == 0 or len2 == 0:
        return 0.0

    match_dist = max(0, max(len1, len2) // 2 - 1)
    matches1, matches2 = [False] * len1, [False] * len2
    num_matches = 0

    for i in range(len1):
        start = max(0, i - match_dist)
        end = min(len2, i + match_dist + 1)
        for j in range(start, end):
            if not matches2[j] and s1[i] == s2[j]:
                matches1[i] = True
                matches2[j] = True
                num_matches += 1
                break

    if num_matches == 0:
        return 0.0

    transpositions = 0
    k = 0
    for i in range(len1):
        if matches1[i]:
            while not matches2[k]:
                k += 1
            if s1[i] != s2[k]:
                transpositions += 1
            k += 1

    jaro = (
        num_matches / len1
        + num_matches / len2
        + (num_matches - transpositions / 2) / num_matches
    ) / 3.0

    prefix = 0
    for i in range(min(4, min(len1, len2))):
        if s1[i] == s2[i]:
            prefix += 1
        else:
            break

    return jaro + (prefix * 0.1 * (1.0 - jaro))


JUNK_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in [
        r"Average rating.*",
        r"Vote count:.*",
        r"No votes so far!.*",
        r"If you have any specific feedback.*",
        r".*is a song by.*",
        r".*Use your computer keyboard to play.*",
        r".*This is an? (?:Easy|Intermediate|Hard|Advanced|Expert|Beginner) song.*",
        r".*The recommended time to play.*",
        r".*is classified in the genres:.*",
        r".*You can also find other similar songs.*",
        r"Rate This Music Sheet",
        r"Submit Rating",
        r"Thank you for rating",
        r"rmp-.*",
        r"^Comments$",
        r".*virtualpiano\.net.*",
        r".*vpsheet\.com.*",
        r".*privacy policy.*",
        r".*cookie.*",
        # VPSheet FAQ / difficulty prose
        r"Its base difficulty is\b.*",
        r".*\bPick Easy\b.*\bNormal\b.*\bHard\b.*",
        r".*\bkey presses\b.*\bchords\b.*",
        r".*\bShift black-key presses\b.*",
        r".*\bsimultaneous bracket chords\b.*",
        r".*\bsingle-finger melody practice\b.*",
        r".*\btwo-voice rhythm\b.*",
        r".*\bfull transcribed texture\b.*",
    ]
]

PROSE_WORDS_RE = re.compile(
    r"\b(?:the|and|for|you|your|song|piano|keyboard|rating|vote|average|genre|"
    r"similar|feedback|comment|recommended|play|playing|click|sheet|music|this|that|"
    r"with|from|here|easy|normal|hard|intermediate|beginner|artist|album|please|"
    r"notes?|below|above|tutorial|learn|free|download|base|difficulty|pick|presses|"
    r"chords?|single|finger|melody|practice|voice|rhythm|full|transcribed|texture|"
    r"version|requires?|contains?|simultaneous|bracket|shift|black|white|roblox|"
    r"into|around|section|starting|approximately|complexity|speed|intensity|"
    r"progressions?|transitions?|accurate|hands?|left|right|tempo)\b",
    re.IGNORECASE,
)

VALID_SHEET_CHARS = PIANO_KEY_SET | set("[]{}|- \t\r\n.,:;'\"")

HTML_OR_JS_MARKERS = (
    "<div", "<script", "<span", "<style", "function(",
    "classname", "http://", "https://", "self.__next_f",
    '"@context"', '"@type"',
)

def count_playable_notes(text: str) -> int:
    if not text:
        return 0
    cleaned = SECTION_HEADER_RE.sub(" ", text)
    cleaned = METADATA_LINE_RE.sub(" ", cleaned)
    return sum(1 for ch in cleaned if ch in PIANO_KEY_SET)

def is_likely_sheet_line(line: str) -> bool:
    s = line.strip()
    if not s:
        return False
    if any(pat.search(s) for pat in JUNK_PATTERNS):
        return False
    if SECTION_HEADER_RE.fullmatch(s):
        return True
    if METADATA_LINE_RE.match(s):
        return False

    non_ws = [ch for ch in s if not ch.isspace()]
    if not non_ws:
        return False

    note_hits = sum(1 for ch in non_ws if ch in PIANO_KEY_SET)
    if note_hits == 0:
        return False

    valid_ratio = sum(1 for ch in non_ws if ch in VALID_SHEET_CHARS) / len(non_ws)
    if valid_ratio < 0.70:
        return False

    # Ignore "(" when it is part of a parenthetical English phrase like "(503 key presses, 0 chords)"
    has_parenthetical = bool(re.search(r"\([^)]*[A-Za-z0-9, ]{2,}[^)]*\)", s))
    syntax_sample = re.sub(r"\([^)]*\)", "", s)
    has_vp_syntax = any(ch in syntax_sample for ch in "[]{}|!@$%^*(")

    prose_hits = len(PROSE_WORDS_RE.findall(s))
    if prose_hits >= 4:
        return False
    if prose_hits >= 2 and (not has_vp_syntax or has_parenthetical or "," in s or ". " in s):
        return False
    if ")" in s and prose_hits >= 1:
        return False

    # Reject ordinary English sentences ending with a period
    if s.endswith(".") and "[" not in s and "|" not in s:
        alpha_words = re.findall(r"\b[A-Za-z]{2,}\b", s)
        if len(alpha_words) >= 4:
            return False

    return True

def is_valid_sheet_candidate(text: str, min_notes: int = 5) -> bool:
    if not text:
        return False
    low = text.lower()
    if any(marker in low for marker in HTML_OR_JS_MARKERS):
        return False
    if count_playable_notes(text) < min_notes:
        return False

    good_lines = 0
    bad_lines = 0
    for line in text.splitlines():
        s = line.strip()
        if not s or SECTION_HEADER_RE.fullmatch(s) or METADATA_LINE_RE.match(s):
            continue
        if is_likely_sheet_line(s):
            good_lines += 1
        else:
            bad_lines += 1

    if good_lines == 0:
        return False
    return (good_lines / (good_lines + bad_lines)) >= 0.65

def sanitize_piano_sheet(text: str, strict_vp: bool = False) -> str:
    if not text:
        return ""

    clean_lines = []
    prev_blank = False
    for line in text.splitlines():
        sline = line.strip()
        if not sline:
            if clean_lines and not prev_blank:
                clean_lines.append("")
                prev_blank = True
            continue

        if any(pat.search(sline) for pat in JUNK_PATTERNS):
            continue
        if strict_vp and not is_likely_sheet_line(sline):
            continue

        clean_lines.append(sline)
        prev_blank = False

    while clean_lines and not clean_lines[-1]:
        clean_lines.pop()

    return "\n".join(clean_lines)


def parse_sheet_string(text: str):
    skip_spans = [(m.start(), m.end()) for m in SECTION_HEADER_RE.finditer(text)]
    for m in METADATA_LINE_RE.finditer(text):
        skip_spans.append((m.start(), m.end()))
    skip_spans.sort()

    tokens = []
    skip_idx = 0
    num_skips = len(skip_spans)
    i, n = 0, len(text)

    while i < n:
        while skip_idx < num_skips and skip_spans[skip_idx][1] <= i:
            skip_idx += 1
        if skip_idx < num_skips and skip_spans[skip_idx][0] <= i < skip_spans[skip_idx][1]:
            i = skip_spans[skip_idx][1]
            continue

        ch = text[i]
        if ch == '[':
            start = i
            chord = []
            i += 1
            while i < n and text[i] != ']':
                if text[i] in PIANO_KEY_SET:
                    chord.append(text[i])
                i += 1
            end = i + 1 if i < n else i
            if chord:
                tokens.append({'type': 'chord', 'keys': chord, 'start': start, 'end': end})
            if i < n:
                i += 1
            continue

        if ch == '{':
            i += 1
            while i < n and text[i] != '}':
                if text[i] in PIANO_KEY_SET:
                    tokens.append({'type': 'fast_key', 'key': text[i], 'start': i, 'end': i + 1})
                i += 1
            if i < n:
                i += 1
            continue

        if ch == ' ':
            tokens.append({'type': 'pause', 'start': i, 'end': i + 1})
        elif ch in ('\n', '|', '-'):
            tokens.append({'type': 'line_pause', 'start': i, 'end': i + 1})
        elif ch in PIANO_KEY_SET:
            tokens.append({'type': 'key', 'key': ch, 'start': i, 'end': i + 1})
        i += 1

    return tokens


def token_delay_multiplier(ttype: str) -> float:
    return {
        'key': 1.0,
        'fast_key': 0.35,
        'chord': 1.0,
        'pause': 0.6,
        'line_pause': 1.2,
    }.get(ttype, 1.0)


def convert_midi_to_vp(midi_path: str, chord_window: float = 0.025):
    import mido

    mid = mido.MidiFile(midi_path)
    raw_notes = []
    elapsed = 0.0

    for msg in mid:
        elapsed += msg.time
        if msg.type == 'note_on' and msg.velocity > 0:
            if getattr(msg, 'channel', 0) == 9:
                continue
            note = msg.note
            while note < 36:
                note += 12
            while note > 96:
                note -= 12
            key_char = PIANO_KEY_MAP[note - 36]
            raw_notes.append((elapsed, key_char))

    if not raw_notes:
        return "", []

    groups = []
    cur_time, cur_keys = raw_notes[0][0], [raw_notes[0][1]]
    for t, k in raw_notes[1:]:
        if t - cur_time <= chord_window:
            if k not in cur_keys:
                cur_keys.append(k)
        else:
            groups.append((cur_time, cur_keys))
            cur_time, cur_keys = t, [k]
    groups.append((cur_time, cur_keys))

    text_parts = []
    events = []
    cursor = 0
    prev_t = groups[0][0]
    line_count = 0

    for idx, (t, keys) in enumerate(groups):
        gap = max(0.0, t - prev_t) if idx > 0 else 0.0
        prev_t = t

        if idx > 0:
            if gap >= 0.75:
                sep = "\n"
                line_count = 0
            elif gap >= 0.28:
                sep = " | " if line_count >= 6 else " "
                if sep == " | ":
                    line_count += 1
            else:
                sep = " "
            if line_count >= 10:
                sep = "\n"
                line_count = 0
            text_parts.append(sep)
            cursor += len(sep)

        ordered = sorted(keys, key=lambda c: KEY_TO_INDEX[c])
        chunk = ordered[0] if len(ordered) == 1 else "[" + "".join(ordered) + "]"
        start = cursor
        text_parts.append(chunk)
        cursor += len(chunk)
        line_count += 1

        events.append({
            'delay_before': gap,
            'keys': ordered,
            'start': start,
            'end': cursor,
        })

    return "".join(text_parts), events


# =============================================================
# CATALOG & SHEET PIPELINE ENGINE (ORIGIN-AWARE CACHE v2)
# =============================================================

CORE_GITHUB_INDEX_URLS = [
    "https://raw.githubusercontent.com/rblxautopiano-alt/autopiano/refs/heads/main/piano_sheets.txt",
    "https://raw.githubusercontent.com/rblxautopiano-alt/autopiano/refs/heads/main/piano_sheets%20(1).txt",
    "https://raw.githubusercontent.com/rblxautopiano-alt/autopiano/refs/heads/main/piano_sheets%20(2).txt",
    "https://raw.githubusercontent.com/rblxautopiano-alt/autopiano/refs/heads/main/piano_sheets%20(3).txt",
    "https://raw.githubusercontent.com/rblxautopiano-alt/autopiano/refs/heads/main/piano_sheets%20(4).txt",
]

IMPROVED_GITHUB_INDEX_URLS = [
    "https://raw.githubusercontent.com/rblxautopiano-alt/autopiano/refs/heads/main/piano_upgrade%20(1to4).txt",
    "https://raw.githubusercontent.com/rblxautopiano-alt/autopiano/refs/heads/main/piano_sheet(1to4-iteration2).txt",
]

CACHE_VERSION = 2
CATALOG_TTL_SECONDS = 24 * 3600


class SheetPipelineEngine:
    def __init__(self, settings: SettingsManager):
        self.settings = settings
        self._thread_local = threading.local()
        self.data_dir = get_app_data_dir()
        self.catalog_cache_path = os.path.join(self.data_dir, "catalog_cache.json")
        self.sheets_cache_path = os.path.join(self.data_dir, "sheets_cache.json")
        self.favorites_path = os.path.join(self.data_dir, "favorites.json")

        self.catalog = []
        self.catalog_map = {}
        self.meta = self._empty_meta()
        self.sheets_cache = {}
        self.favorites = set()
        self.lock = threading.Lock()

        # Background incremental sync state
        self._sync_lock = threading.Lock()
        self._syncing_origins = set()
        self._failed_origins = {}
        self._sync_active = False

        self._load_local_state()

    @staticmethod
    def _empty_meta():
        return {
            "fetched_origins": [],
        }

    def _get_session(self) -> requests.Session:
        sess = getattr(self._thread_local, "session", None)
        if sess is None:
            sess = requests.Session()
            sess.headers.update({
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            })
            self._thread_local.session = sess
        return sess

    @staticmethod
    def _strip_ld_json_scripts(html_text: str) -> str:
        return re.sub(
            r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>.*?</script>',
            "",
            html_text,
            flags=re.IGNORECASE | re.DOTALL,
        )

    def _extract_next_f_payload(self, html_text: str) -> str:
        chunks = []
        for m in re.finditer(r'self\.__next_f\.push\(\[\d+,\s*"((?:\\.|[^"\\])*)"\]\)', html_text):
            raw = m.group(1)
            try:
                chunks.append(json.loads(f'"{raw}"'))
            except Exception:
                chunks.append(self._decode_json_str(raw))
        return "".join(chunks)

    @staticmethod
    def _pick_best_sheet(candidates):
        best_sheet, best_notes = None, 0
        for cand in candidates:
            if not cand:
                continue
            cleaned = sanitize_piano_sheet(html.unescape(str(cand)))
            if not is_valid_sheet_candidate(cleaned):
                continue
            notes = count_playable_notes(cleaned)
            if notes > best_notes:
                best_notes = notes
                best_sheet = cleaned
        return best_sheet

    def _collect_json_sheet_values(self, obj, target_keys, out):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in target_keys and isinstance(v, str) and len(v) > 10:
                    out.append(v)
                else:
                    self._collect_json_sheet_values(v, target_keys, out)
        elif isinstance(obj, list):
            for item in obj:
                self._collect_json_sheet_values(item, target_keys, out)

    @staticmethod
    def _resolve_rsc_ref(rsc_bytes: bytes, ref_id: str):
        m = re.search(
            rb"(?:^|\n)" + re.escape(ref_id.encode("ascii")) + rb":T([0-9a-fA-F]+),",
            rsc_bytes,
        )
        if not m:
            return None
        length = int(m.group(1), 16)
        start = m.end()
        return rsc_bytes[start:start + length].decode("utf-8", errors="ignore")

    @staticmethod
    def song_id(song: dict) -> str:
        return f"{song['source']}:{song['slug']}"

    def _load_local_state(self):
        try:
            if os.path.exists(self.sheets_cache_path):
                with open(self.sheets_cache_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        self.sheets_cache = data
        except Exception:
            pass

        try:
            if os.path.exists(self.favorites_path):
                with open(self.favorites_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        self.favorites = set(data)
        except Exception:
            pass

    def toggle_favorite(self, song: dict) -> bool:
        sid = self.song_id(song)
        with self.lock:
            if sid in self.favorites:
                self.favorites.discard(sid)
                state = False
            else:
                self.favorites.add(sid)
                state = True
            favs_copy = sorted(self.favorites)
        try:
            atomic_write_json(self.favorites_path, favs_copy)
        except Exception:
            pass
        return state

    def is_favorite(self, song: dict) -> bool:
        with self.lock:
            return self.song_id(song) in self.favorites

    def _save_sheet_cache(self, sid: str, content: str):
        with self.lock:
            self.sheets_cache[sid] = content
            if len(self.sheets_cache) > 500:
                oldest_key = next(iter(self.sheets_cache))
                del self.sheets_cache[oldest_key]
            cache_copy = dict(self.sheets_cache)
        try:
            atomic_write_json(self.sheets_cache_path, cache_copy)
        except Exception:
            pass

    def get_active_origins(self) -> set:
        origins = set()
        if self.settings.get("enable_core_github_index", True):
            origins.add("core_github")
        if self.settings.get("enable_improved_index", False):
            origins.add("improved_github")
        for u in self.settings.get("custom_index_urls", []):
            u = str(u).strip()
            if u.startswith("http://") or u.startswith("https://"):
                origins.add(f"custom:{u}")
        for p in self.settings.enabled_providers():
            origins.add(f"sitemap:{p}")
        return origins

    def get_missing_origins(self) -> list:
        active = self.get_active_origins()
        with self.lock:
            fetched = set(self.meta.get("fetched_origins", []))
        return sorted(active - fetched)

    def get_origin_counts(self) -> dict:
        enabled = self.settings.enabled_providers()
        counts = {}
        with self.lock:
            for it in self.catalog:
                src = it["source"]
                origins = it.get("origins", [])
                for o in origins:
                    # For index stats, count songs belonging to currently enabled providers
                    if src in enabled or o == f"sitemap:{src}":
                        counts[o] = counts.get(o, 0) + 1
        return counts

    def is_origin_fetched(self, origin: str) -> bool:
        with self.lock:
            return origin in self.meta.get("fetched_origins", [])

    def is_origin_syncing(self, origin: str) -> bool:
        with self._sync_lock:
            return origin in self._syncing_origins

    def get_origin_error(self, origin: str):
        with self._sync_lock:
            return self._failed_origins.get(origin)

    def _rebuild_search_index_locked(self):
        enabled = self.settings.enabled_providers()
        active_origins = self.get_active_origins()
        active_count = 0

        for item in self.catalog:
            origins = item.get("origins", [])
            active_item_origins = [o for o in origins if o in active_origins]
            is_active = (item["source"] in enabled) and bool(active_item_origins)
            item["_active"] = is_active
            if is_active:
                active_count += 1
                origin_tags = item.get("originTags", {})
                tag_parts = [origin_tags[o] for o in active_item_origins if o in origin_tags and origin_tags[o]]
                searchable = item["baseSearchable"]
                if tag_parts:
                    searchable = searchable + " " + " ".join(tag_parts)
                item["_searchable"] = searchable
                item["_condensed"] = condense_text(searchable)
        return active_count

    def rebuild_active_index(self) -> int:
        with self.lock:
            return self._rebuild_search_index_locked()

    def _load_catalog_cache(self, allow_expired: bool = False):
        """Returns ('ok' | 'expired' | 'miss')."""
        try:
            if not os.path.exists(self.catalog_cache_path):
                return "miss"
            with open(self.catalog_cache_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data.get("version") != CACHE_VERSION:
                return "miss"
            ts = data.get("timestamp", 0)
            items = data.get("items", [])
            meta = data.get("meta", self._empty_meta())
            if not items:
                return "miss"
            expired = (time.time() - ts) > CATALOG_TTL_SECONDS
            if expired and not allow_expired:
                return "expired"
            with self.lock:
                self.catalog = items
                self.meta = {
                    "fetched_origins": list(meta.get("fetched_origins", [])),
                }
                self.catalog_map = {
                    f"{normalize_key(it['rawTitle'])}_{it['source']}": it
                    for it in items
                }
                self._rebuild_search_index_locked()
            return "expired" if expired else "ok"
        except Exception:
            return "miss"

    def _save_catalog_cache(self):
        try:
            with self.lock:
                # Strip ephemeral underscore fields before saving
                clean_items = []
                for it in self.catalog:
                    clean_items.append({
                        "title": it["title"],
                        "rawTitle": it["rawTitle"],
                        "slug": it["slug"],
                        "source": it["source"],
                        "sheet": it.get("sheet"),
                        "cleanTitle": it["cleanTitle"],
                        "cleanSlug": it["cleanSlug"],
                        "baseSearchable": it["baseSearchable"],
                        "origins": list(it.get("origins", [])),
                        "originTags": dict(it.get("originTags", {})),
                    })
                meta_copy = {
                    "fetched_origins": sorted(set(self.meta.get("fetched_origins", []))),
                }
            atomic_write_json(self.catalog_cache_path, {
                "version": CACHE_VERSION,
                "timestamp": time.time(),
                "meta": meta_copy,
                "items": clean_items,
            })
        except Exception as e:
            print(f"Cache save error: {e}")

    def _add_song(self, title, slug, source, origin, sheet=None, custom_tags=""):
        slug_clean = slug.lower().strip()
        if not slug_clean or len(slug_clean) < 2:
            return

        clean_key = f"{normalize_key(title)}_{source}"
        normalized_tags = re.sub(r"[/\_,\-]", " ", custom_tags).lower().strip()

        with self.lock:
            if clean_key in self.catalog_map:
                existing = self.catalog_map[clean_key]
                origins = existing.setdefault("origins", [])
                if origin not in origins:
                    origins.append(origin)
                if normalized_tags:
                    otags = existing.setdefault("originTags", {})
                    prev = otags.get(origin, "")
                    if normalized_tags not in prev:
                        otags[origin] = (prev + " " + normalized_tags).strip()
                if sheet and not existing.get("sheet"):
                    existing["sheet"] = sheet
            else:
                display_title = title if "[" in title else f"{title} [{source.title()}]"
                base_searchable = f"{display_title} {slug_clean}".lower()
                item = {
                    "title": display_title,
                    "rawTitle": title,
                    "slug": slug_clean,
                    "source": source,
                    "sheet": sheet,
                    "cleanTitle": normalize_key(display_title),
                    "cleanSlug": slug_clean,
                    "baseSearchable": base_searchable,
                    "origins": [origin],
                    "originTags": {origin: normalized_tags} if normalized_tags else {},
                }
                self.catalog.append(item)
                self.catalog_map[clean_key] = item

    def _fetch_github_url(self, url: str, origin: str) -> bool:
        try:
            resp = self._get_session().get(url, timeout=12)
            if resp.status_code != 200:
                print(f"GitHub HTTP {resp.status_code}: {url}")
                return False
            for line in resp.text.splitlines():
                line = line.strip()
                if not line or line.startswith("#") or line.startswith("//"):
                    continue

                tags_str = ""
                if " - " in line:
                    parts = line.split(" - ")
                    title_src = parts[0].strip()
                    tags_str = " ".join(parts[1:]).strip()
                else:
                    title_src = line

                match = re.match(r"^(.*?)\s*\[([^\]]+)\]$", title_src.strip())
                if match:
                    raw_title = match.group(1).strip()
                    src_bracket = match.group(2).strip().lower()
                else:
                    raw_title = title_src.strip()
                    src_bracket = "vpsheet"

                if "virtualpiano" in src_bracket:
                    source = "virtualpiano"
                elif "playpianosheets" in src_bracket:
                    source = "playpianosheets"
                else:
                    source = "vpsheet"

                slug = re.sub(r"[^\w\-_]", "", raw_title.lower().replace(" ", "-"))
                full_tags = f"{tags_str} {line}".lower()
                self._add_song(raw_title, slug, source, origin=origin, custom_tags=full_tags)
            return True
        except Exception as e:
            print(f"GitHub fetch error ({url}): {e}")
            return False

    def _fetch_sitemap_url(self, url: str, source: str, pattern: str, origin: str) -> bool:
        try:
            resp = self._get_session().get(url, timeout=8)
            if resp.status_code != 200:
                return False
            for slug in set(re.findall(pattern, resp.text)):
                if slug.lower() not in ("all", "maker", "updates", "search", "category", "tag"):
                    self._add_song(slug.replace("-", " ").title(), slug, source, origin=origin)
            return True
        except Exception as e:
            print(f"Sitemap error ({url}): {e}")
            return False

    def _fetch_origin_group(self, origin: str) -> tuple:
        """Fetch one origin tag. Returns (ok: bool, err_msg: str|None)."""
        urls_ok = 0
        total = 0
        if origin == "core_github":
            with ThreadPoolExecutor(max_workers=5) as ex:
                results = list(ex.map(lambda u: self._fetch_github_url(u, origin), CORE_GITHUB_INDEX_URLS))
            total = len(results)
            urls_ok = sum(1 for r in results if r)
        elif origin == "improved_github":
            total = len(IMPROVED_GITHUB_INDEX_URLS)
            urls_ok = sum(1 for u in IMPROVED_GITHUB_INDEX_URLS if self._fetch_github_url(u, origin))
        elif origin.startswith("custom:"):
            url = origin[len("custom:"):]
            total = 1
            urls_ok = 1 if self._fetch_github_url(url, origin) else 0
        elif origin == "sitemap:playpianosheets":
            sms = [f"https://playpianosheets.com/{sm}" for sm in ("sitemap-0.xml", "sitemap-1.xml", "sitemap-2.xml", "sitemap.xml")]
            with ThreadPoolExecutor(max_workers=4) as ex:
                results = list(ex.map(
                    lambda u: self._fetch_sitemap_url(u, "playpianosheets", r"playpianosheets\.com/sheets/([\w\-_]+)", origin),
                    sms,
                ))
            total = len(results)
            urls_ok = sum(1 for r in results if r)
        elif origin == "sitemap:vpsheet":
            total = 1
            urls_ok = 1 if self._fetch_sitemap_url(
                "https://vpsheet.com/sitemap.xml", "vpsheet", r"vpsheet\.com/sheet/([\w\-_]+)", origin
            ) else 0
        elif origin == "sitemap:virtualpiano":
            sms = [f"https://virtualpiano.net/{sm}" for sm in (
                "music_sheet-sitemap.xml", "music_sheet-sitemap1.xml", "wp-sitemap-posts-music_sheet-1.xml"
            )]
            with ThreadPoolExecutor(max_workers=3) as ex:
                results = list(ex.map(
                    lambda u: self._fetch_sitemap_url(u, "virtualpiano", r"virtualpiano\.net/music-sheet/([\w\-_]+)", origin),
                    sms,
                ))
            total = len(results)
            urls_ok = sum(1 for r in results if r)

        if urls_ok > 0:
            return True, None
        return False, f"Failed ({urls_ok}/{total})"

    def sync_origins(self, origins_to_fetch, status_cb, on_done_cb=None, clear_all: bool = False):
        """Synchronously fetches the given origins and merges into the live catalog."""
        if clear_all:
            with self.lock:
                self.catalog = []
                self.catalog_map = {}
                self.meta = self._empty_meta()
            with self._sync_lock:
                self._failed_origins.clear()

        origins = [o for o in origins_to_fetch]
        if not origins:
            active_count = self.rebuild_active_index()
            status_cb(f"Ready — {active_count} active songs")
            if on_done_cb:
                on_done_cb()
            return

        with self._sync_lock:
            for o in origins:
                self._syncing_origins.add(o)
                self._failed_origins.pop(o, None)

        pretty = [o.replace("sitemap:", "").replace("_github", "") for o in origins]
        status_cb(f"Syncing: {', '.join(pretty[:3])}{'...' if len(pretty) > 3 else ''}")

        try:
            with ThreadPoolExecutor(max_workers=min(6, max(1, len(origins)))) as ex:
                futures = {o: ex.submit(self._fetch_origin_group, o) for o in origins}
                for o, fut in futures.items():
                    ok, err = fut.result()
                    if ok:
                        with self.lock:
                            if o not in self.meta["fetched_origins"]:
                                self.meta["fetched_origins"].append(o)
                        with self._sync_lock:
                            self._failed_origins.pop(o, None)
                    else:
                        with self._sync_lock:
                            self._failed_origins[o] = err or "Failed"

            with self.lock:
                if self.catalog:
                    self.catalog.sort(key=lambda x: x["title"].lower())
                active_count = self._rebuild_search_index_locked()
                total_count = len(self.catalog)

            if total_count > 0:
                self._save_catalog_cache()
                with self._sync_lock:
                    n_fail = len([o for o in origins if o in self._failed_origins])
                if n_fail:
                    status_cb(f"Ready — {active_count} active songs ({n_fail} source(s) failed)")
                else:
                    status_cb(f"Ready — {active_count} active songs ({total_count} cached)")
            else:
                status_cb("Failed to fetch catalog (check connection)")
        finally:
            with self._sync_lock:
                for o in origins:
                    self._syncing_origins.discard(o)
            if on_done_cb:
                on_done_cb()

    def ensure_active_origins_async(self, status_cb, on_update_cb=None):
        """Immediately rebuilds active view, then auto-fetches any newly enabled unfetched origins."""
        self.rebuild_active_index()
        if on_update_cb:
            on_update_cb()

        with self._sync_lock:
            if self._sync_active:
                return
            missing = [o for o in self.get_missing_origins() if o not in self._syncing_origins]
            if not missing:
                return
            self._sync_active = True

        def worker():
            try:
                while True:
                    with self._sync_lock:
                        next_missing = [o for o in self.get_missing_origins() if o not in self._syncing_origins and o not in self._failed_origins]
                    if not next_missing:
                        break
                    self.sync_origins(next_missing, status_cb, on_done_cb=on_update_cb, clear_all=False)
            finally:
                with self._sync_lock:
                    self._sync_active = False
                if on_update_cb:
                    on_update_cb()

        threading.Thread(target=worker, daemon=True).start()

    def clear_origin_errors(self, origins=None):
        with self._sync_lock:
            if origins is None:
                self._failed_origins.clear()
            else:
                for o in origins:
                    self._failed_origins.pop(o, None)

    def init_catalog_async(self, status_cb, force_refresh: bool = False, on_update_cb=None):
        if force_refresh:
            self.clear_origin_errors()
            self.sync_origins(sorted(self.get_active_origins()), status_cb, on_done_cb=on_update_cb, clear_all=True)
            return

        cache_state = self._load_catalog_cache(allow_expired=False)
        if cache_state == "ok":
            active_count = self.rebuild_active_index()
            with self.lock:
                total = len(self.catalog)
            status_cb(f"Ready — {active_count} active songs ({total} cached)")
            if on_update_cb:
                on_update_cb()
            # Automatically fetch any newly enabled origin that wasn't in the cache
            missing = self.get_missing_origins()
            if missing:
                self.sync_origins(missing, status_cb, on_done_cb=on_update_cb, clear_all=False)
            return

        # Cache miss or expired: try fetching fresh for active origins
        self.sync_origins(sorted(self.get_active_origins()), status_cb, on_done_cb=on_update_cb, clear_all=True)
        with self.lock:
            empty = len(self.catalog) == 0
        if empty and self._load_catalog_cache(allow_expired=True) != "miss":
            active_count = self.rebuild_active_index()
            status_cb(f"Offline mode — {active_count} songs from expired cache")
            if on_update_cb:
                on_update_cb()

    def search_fuzzy(self, query: str, favs_only: bool = False):
        with self.lock:
            snapshot = [it for it in self.catalog if it.get("_active", False)]
            favs = set(self.favorites)

        if favs_only:
            snapshot = [it for it in snapshot if self.song_id(it) in favs]

        q_raw = query.lower().strip()
        if not q_raw:
            return snapshot

        q_clean = condense_text(q_raw)
        tokens = re.findall(r'\w+', q_raw)
        tokens_clean = [condense_text(tok) for tok in tokens if tok]

        scored = []
        for item in snapshot:
            searchable = item.get("_searchable", item["baseSearchable"])
            condensed = item.get("_condensed", condense_text(searchable))
            score = 0.0

            if q_clean in condensed or q_clean in searchable:
                score = 1.0
                if q_clean in item["cleanTitle"]:
                    score = 1.05
            elif tokens:
                hits = sum(
                    1 for tok, ctok in zip(tokens, tokens_clean)
                    if tok in searchable or ctok in condensed
                )
                token_ratio = hits / len(tokens)
                if token_ratio == 1.0:
                    score = 0.95
                elif token_ratio > 0:
                    jaro = jaro_winkler_fast(q_clean, item["cleanTitle"])
                    score = (token_ratio * 0.60) + (jaro * 0.40)

            if score > 0.20:
                scored.append((score, item))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [x[1] for x in scored]

    @staticmethod
    def _decode_json_str(raw: str) -> str:
        try:
            return json.loads(f'"{raw}"')
        except Exception:
            return raw.replace("\\n", "\n").replace("\\t", "\t").replace("\\r", "").replace('\\"', '"')

    def extract_vpsheet_max_notes(self, html_text: str):
        if not html_text:
            return None

        # Tier 1: Explicit textSheet/text_sheet inside Next.js App Router RSC payload
        rsc_text = self._extract_next_f_payload(html_text)
        if rsc_text:
            rsc_bytes = rsc_text.encode("utf-8", errors="ignore")
            t1 = []
            for m in re.finditer(r'"(?:textSheet|text_sheet)"\s*:\s*"((?:\\.|[^"\\])*)"', rsc_text):
                val = self._decode_json_str(m.group(1))
                if val.startswith("$") and re.fullmatch(r"\$[0-9a-zA-Z]+", val):
                    resolved = self._resolve_rsc_ref(rsc_bytes, val[1:])
                    if resolved:
                        t1.append(resolved)
                else:
                    t1.append(val)
            best = self._pick_best_sheet(t1)
            if best:
                return best

        # Tier 2: Explicit textSheet/text_sheet directly in HTML (skip JSON-LD FAQ schema)
        no_ld = self._strip_ld_json_scripts(html_text)
        t2 = [
            self._decode_json_str(m.group(1))
            for m in re.finditer(r'"(?:textSheet|text_sheet)"\s*:\s*"((?:\\.|[^"\\])*)"', no_ld)
        ]
        best = self._pick_best_sheet(t2)
        if best:
            return best

        # Tier 3: Actual <pre> blocks in rendered HTML
        soup = BeautifulSoup(no_ld, 'html.parser')
        for bad in soup.select("script, style, nav, footer, header"):
            bad.decompose()
        t3 = [pre.get_text("\n") for pre in soup.find_all('pre')]
        best = self._pick_best_sheet(t3)
        if best:
            return best

        # Tier 4: Fallback to "sheet"/"content" JSON keys (NEVER generic "text")
        t4 = [
            self._decode_json_str(m.group(1))
            for m in re.finditer(r'"(?:sheet|content)"\s*:\s*"((?:\\.|[^"\\])*)"', no_ld)
        ]
        return self._pick_best_sheet(t4)

    def _fetch_from_source(self, source: str, slug: str):
        sess = self._get_session()
        if source == "playpianosheets":
            resp = sess.get(f"https://playpianosheets.com/sheets/{slug}", timeout=8)
            if resp.status_code == 200:
                html_text = resp.text
                try:
                    soup = BeautifulSoup(html_text, 'html.parser')
                    script = soup.find('script', id='__NEXT_DATA__')
                    if script and script.string:
                        data = json.loads(script.string)
                        pp = data.get('props', {}).get('pageProps', {})
                        sheet_obj = pp.get('sheet', {}) or pp.get('data', {})
                        content = sheet_obj.get('content') or sheet_obj.get('sheet') or sheet_obj.get('textSheet')
                        if content and len(str(content)) > 10:
                            cleaned = sanitize_piano_sheet(html.unescape(str(content)))
                            if is_valid_sheet_candidate(cleaned):
                                return cleaned
                except Exception:
                    pass

                m = re.search(r'"content"\s*:\s*"((?:\\.|[^"\\])*)"', html_text)
                if m:
                    decoded = sanitize_piano_sheet(html.unescape(self._decode_json_str(m.group(1))))
                    if is_valid_sheet_candidate(decoded):
                        return decoded

                toks = re.findall(r'<span id="token-\d+"[^>]*>(.*?)</span>', html_text)
                if toks:
                    clean_toks = [re.sub(r'<[^>]+>', '', t).strip() for t in toks if t.strip()]
                    if clean_toks:
                        return sanitize_piano_sheet(html.unescape(" ".join(clean_toks)))

        elif source == "vpsheet":
            resp = sess.get(f"https://vpsheet.com/sheet/{slug}", timeout=8)
            if resp.status_code == 200:
                html_text = resp.text
                try:
                    soup = BeautifulSoup(html_text, 'html.parser')
                    script = soup.find('script', id='__NEXT_DATA__')
                    if script and script.string:
                        data = json.loads(script.string)
                        pp = data.get('props', {}).get('pageProps', {})
                        cands = []
                        self._collect_json_sheet_values(
                            pp, ("textSheet", "text_sheet", "content", "sheet"), cands
                        )
                        best = self._pick_best_sheet(cands)
                        if best:
                            return best
                except Exception:
                    pass

                extracted = self.extract_vpsheet_max_notes(html_text)
                if extracted:
                    return extracted

        elif source == "virtualpiano":
            resp = sess.get(f"https://virtualpiano.net/music-sheet/{slug}/", timeout=8)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, 'html.parser')
                for bad in soup.select(".rmp-widgets-container, #comments, .comments-area, footer, nav, script, style"):
                    bad.decompose()

                containers = soup.select("div.music-sheet, div.vp-sheet, div#sheet, article .entry-content, .entry-content")
                search_roots = containers if containers else [soup]

                paras = []
                for root in search_roots:
                    for el in root.find_all(['pre', 'p']):
                        txt = el.get_text("\n")
                        for line in txt.splitlines():
                            cleaned = re.sub(r'[ \t]+', ' ', line).strip()
                            if len(cleaned) >= 2 and is_likely_sheet_line(cleaned):
                                paras.append(cleaned)
                    if paras:
                        break

                if paras:
                    return sanitize_piano_sheet(html.unescape("\n".join(paras)), strict_vp=True)
        return None

    def fetch_sheet_content(self, song: dict, force_refresh: bool = False):
        if song.get("sheet") and len(song["sheet"]) > 10:
            return sanitize_piano_sheet(song["sheet"]), "inline"

        sid = self.song_id(song)
        if not force_refresh:
            with self.lock:
                cached = self.sheets_cache.get(sid)
            if cached:
                cleaned = sanitize_piano_sheet(cached)
                if is_valid_sheet_candidate(cleaned):
                    return cleaned, "cache"
                # Evict poisoned cache entry (e.g. old FAQ prose) and re-fetch
                with self.lock:
                    self.sheets_cache.pop(sid, None)
                    cache_copy = dict(self.sheets_cache)
                try:
                    atomic_write_json(self.sheets_cache_path, cache_copy)
                except Exception:
                    pass

        try:
            content = self._fetch_from_source(song["source"], song["slug"])
            if content and is_valid_sheet_candidate(content):
                self._save_sheet_cache(sid, content)
                return content, song["source"]
        except Exception as e:
            print(f"Sheet fetch error ({song['title']}): {e}")

        enabled = self.settings.enabled_providers()
        base_clean = normalize_key(song["rawTitle"])
        with self.lock:
            alts = [
                it for it in self.catalog
                if it["source"] != song["source"]
                and it["source"] in enabled
                and normalize_key(it["rawTitle"]) == base_clean
            ]
        for alt in alts[:2]:
            try:
                content = self._fetch_from_source(alt["source"], alt["slug"])
                if content and is_valid_sheet_candidate(content):
                    self._save_sheet_cache(sid, content)
                    return content, f"fallback: {alt['source']}"
            except Exception:
                continue

        return None, "error"


# =============================================================
# SPEECH-BUBBLE CALLOUT POINTING TO SETTINGS BUTTON
# =============================================================

class SettingsCalloutBubble:
    WIDTH = 300
    HEIGHT = 152
    ARROW_H = 12
    ARROW_HALF_W = 10
    RADIUS = 12

    def __init__(self, app: "PianoAutoplayerGUI"):
        self.app = app
        self.root = app.root
        self.anchor = app.settings_btn
        self.win = None
        self.canvas = None
        self.inner = None
        self._last_geom = None
        self._bind_ids = []
        self._build()

    def _build(self):
        t = self.app.settings.get_theme()
        win = tk.Toplevel(self.root)
        self.win = win
        win.withdraw()
        win.overrideredirect(True)
        win.transient(self.root)
        win.attributes("-topmost", self.app.topmost_var.get())
        win.configure(bg=BUBBLE_TRANS_KEY)
        try:
            win.wm_attributes("-transparentcolor", BUBBLE_TRANS_KEY)
        except Exception:
            pass

        total_h = self.HEIGHT + self.ARROW_H
        self.canvas = tk.Canvas(
            win,
            width=self.WIDTH,
            height=total_h,
            bg=BUBBLE_TRANS_KEY,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack()

        self.inner = tk.Frame(self.canvas, bg=t["card"], bd=0, highlightthickness=0)

        self.title_lbl = tk.Label(
            self.inner,
            text="Start Here: Enable Essentials",
            bg=t["card"],
            fg=t["accent"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        )
        self.title_lbl.pack(fill=tk.X, pady=(0, 4))

        self.body_lbl = tk.Label(
            self.inner,
            text=(
                "Click ⚙ Settings to turn on & download the "
                "Improved Index Search Links, toggle providers, "
                "switch themes, or unlock free resizing."
            ),
            bg=t["card"],
            fg=t["fg"],
            font=("Segoe UI", 8),
            justify=tk.LEFT,
            wraplength=self.WIDTH - 30,
            anchor="w",
        )
        self.body_lbl.pack(fill=tk.X, pady=(0, 10))

        self.btn_row = tk.Frame(self.inner, bg=t["card"])
        self.btn_row.pack(fill=tk.X)

        self.never_btn = tk.Button(
            self.btn_row,
            text="Never see",
            bg=t["btn_bg"],
            fg=t["muted"],
            activebackground=t["btn_active_bg"],
            activeforeground=t["btn_active_fg"],
            relief="solid",
            bd=1,
            font=("Segoe UI", 8),
            padx=7,
            pady=2,
            cursor="hand2",
            command=self._on_never,
        )
        self.never_btn.pack(side=tk.LEFT)

        self.close_btn = tk.Button(
            self.btn_row,
            text="Close",
            bg=t["btn_bg"],
            fg=t["fg"],
            activebackground=t["btn_active_bg"],
            activeforeground=t["btn_active_fg"],
            relief="solid",
            bd=1,
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=2,
            cursor="hand2",
            command=self.destroy,
        )
        self.close_btn.pack(side=tk.RIGHT, padx=(5, 0))

        self.open_btn = tk.Button(
            self.btn_row,
            text="⚙ Settings",
            bg=t["action_bg"],
            fg=t["action_fg"],
            activebackground=t["action_active_bg"],
            activeforeground=t["action_fg"],
            relief="flat",
            bd=0,
            font=("Segoe UI", 8, "bold"),
            padx=9,
            pady=3,
            cursor="hand2",
            command=self._on_open_settings,
        )
        self.open_btn.pack(side=tk.RIGHT)

        self._inner_win_id = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")

        # Keep anchored when the main window moves, resizes, minimizes, or restores
        b1 = self.root.bind("<Configure>", self._on_root_configure, add="+")
        b2 = self.root.bind("<Unmap>", self._on_root_unmap, add="+")
        b3 = self.root.bind("<Map>", self._on_root_map, add="+")
        self._bind_ids = [("<Configure>", b1), ("<Unmap>", b2), ("<Map>", b3)]

        self.reposition(force=True)
        win.deiconify()
        win.lift()

    def _draw_bubble(self, arrow_x: int, arrow_on_top: bool):
        t = self.app.settings.get_theme()
        c = self.canvas
        c.delete("bubble_shape")

        w = self.WIDTH
        h = self.HEIGHT
        ah = self.ARROW_H
        aw = self.ARROW_HALF_W
        r = self.RADIUS
        fill = t["card"]
        edge = t["accent"]

        y0 = ah if arrow_on_top else 1
        y1 = y0 + h - 2
        x0 = 1
        x1 = w - 2

        # Clamp arrow cleanly away from rounded corners
        ax = max(x0 + r + aw + 2, min(x1 - r - aw - 2, arrow_x))

        # Rounded rect fill (2 rects + 4 corner ovals => crisp non-antialiased mask)
        c.create_rectangle(x0 + r, y0, x1 - r, y1, fill=fill, outline=fill, tags="bubble_shape")
        c.create_rectangle(x0, y0 + r, x1, y1 - r, fill=fill, outline=fill, tags="bubble_shape")
        for cx0, cy0 in ((x0, y0), (x1 - 2 * r, y0), (x0, y1 - 2 * r), (x1 - 2 * r, y1 - 2 * r)):
            c.create_oval(cx0, cy0, cx0 + 2 * r, cy0 + 2 * r, fill=fill, outline=fill, tags="bubble_shape")

        # Rounded rect border
        c.create_arc(x0, y0, x0 + 2 * r, y0 + 2 * r, start=90, extent=90, style=tk.ARC, outline=edge, width=2, tags="bubble_shape")
        c.create_arc(x1 - 2 * r, y0, x1, y0 + 2 * r, start=0, extent=90, style=tk.ARC, outline=edge, width=2, tags="bubble_shape")
        c.create_arc(x0, y1 - 2 * r, x0 + 2 * r, y1, start=180, extent=90, style=tk.ARC, outline=edge, width=2, tags="bubble_shape")
        c.create_arc(x1 - 2 * r, y1 - 2 * r, x1, y1, start=270, extent=90, style=tk.ARC, outline=edge, width=2, tags="bubble_shape")
        c.create_line(x0, y0 + r, x0, y1 - r, fill=edge, width=2, tags="bubble_shape")
        c.create_line(x1, y0 + r, x1, y1 - r, fill=edge, width=2, tags="bubble_shape")
        c.create_line(x0 + r, y0, x1 - r, y0, fill=edge, width=2, tags="bubble_shape")
        c.create_line(x0 + r, y1, x1 - r, y1, fill=edge, width=2, tags="bubble_shape")

        # Seamless triangular pointer aimed straight at the Settings button
        if arrow_on_top:
            c.create_polygon(ax - aw + 1, y0 + 2, ax, 1, ax + aw - 1, y0 + 2, fill=fill, outline="", tags="bubble_shape")
            c.create_line(ax - aw, y0, ax, 1, fill=edge, width=2, tags="bubble_shape")
            c.create_line(ax, 1, ax + aw, y0, fill=edge, width=2, tags="bubble_shape")
        else:
            tip_y = y1 + ah - 1
            c.create_polygon(ax - aw + 1, y1 - 2, ax, tip_y, ax + aw - 1, y1 - 2, fill=fill, outline="", tags="bubble_shape")
            c.create_line(ax - aw, y1, ax, tip_y, fill=edge, width=2, tags="bubble_shape")
            c.create_line(ax, tip_y, ax + aw, y1, fill=edge, width=2, tags="bubble_shape")

        c.tag_lower("bubble_shape")
        c.coords(self._inner_win_id, 14, y0 + 13)
        c.itemconfigure(self._inner_win_id, width=w - 28, height=h - 24)

    def restyle(self):
        if not self.exists():
            return
        t = self.app.settings.get_theme()
        self.inner.configure(bg=t["card"])
        self.btn_row.configure(bg=t["card"])
        self.title_lbl.configure(bg=t["card"], fg=t["accent"])
        self.body_lbl.configure(bg=t["card"], fg=t["fg"])
        self.never_btn.configure(bg=t["btn_bg"], fg=t["muted"], activebackground=t["btn_active_bg"], activeforeground=t["btn_active_fg"])
        self.close_btn.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_active_bg"], activeforeground=t["btn_active_fg"])
        self.open_btn.configure(bg=t["action_bg"], fg=t["action_fg"], activebackground=t["action_active_bg"], activeforeground=t["action_fg"])
        self.reposition(force=True)

    def reposition(self, force=False):
        if not self.exists():
            return
        self.root.update_idletasks()
        if not self.anchor.winfo_ismapped():
            return

        ax_root = self.anchor.winfo_rootx() + self.anchor.winfo_width() // 2
        ay_top = self.anchor.winfo_rooty()
        ay_bot = ay_top + self.anchor.winfo_height()

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        total_h = self.HEIGHT + self.ARROW_H

        # Align right side close to the button's right edge so it stays tidy over the app
        bx = self.anchor.winfo_rootx() + self.anchor.winfo_width() - self.WIDTH + 10
        bx = max(8, min(sw - self.WIDTH - 8, bx))

        arrow_on_top = (ay_bot + 2 + total_h <= sh - 20)
        by = (ay_bot + 2) if arrow_on_top else max(8, ay_top - total_h - 2)

        arrow_x_local = ax_root - bx
        geom_key = (bx, by, arrow_x_local, arrow_on_top)
        if not force and geom_key == self._last_geom:
            return
        self._last_geom = geom_key

        self._draw_bubble(arrow_x_local, arrow_on_top)
        self.win.geometry(f"{self.WIDTH}x{total_h}+{bx}+{by}")

    def _on_root_configure(self, event):
        if event.widget is self.root and self.exists():
            self.reposition()

    def _on_root_unmap(self, event):
        if event.widget is self.root and self.exists():
            self.win.withdraw()

    def _on_root_map(self, event):
        if event.widget is self.root and self.exists():
            self.win.deiconify()
            self.reposition(force=True)

    def _on_never(self):
        self.app.settings.set("hide_startup_popup", True)
        self.destroy()

    def _on_open_settings(self):
        self.destroy()
        self.app._open_settings_dialog()

    def set_topmost(self, top: bool):
        if self.exists():
            self.win.attributes("-topmost", top)

    def exists(self) -> bool:
        return self.win is not None and bool(self.win.winfo_exists())

    def destroy(self):
        if self.win is None:
            return
        for seq, fid in self._bind_ids:
            try:
                self.root.unbind(seq, fid)
            except Exception:
                pass
        self._bind_ids.clear()
        try:
            if self.win.winfo_exists():
                self.win.destroy()
        except Exception:
            pass
        self.win = None
        if self.app._bubble is self:
            self.app._bubble = None


# =============================================================
# THEMED PRO GUI
# =============================================================

class PianoAutoplayerGUI:
    def __init__(self, root):
        self.root = root
        self.settings = SettingsManager()
        self.root.title("Roblox Piano Autoplayer")
        self.root.geometry("580x820")

        ico_file = resource_path("my_icon.ico")
        if os.path.exists(ico_file):
            try:
                self.root.iconbitmap(ico_file)
            except Exception:
                pass

        self.root.attributes("-topmost", True)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self.driver = DirectInputKeyboardDriver()
        self.pipeline = SheetPipelineEngine(self.settings)

        # Playback state
        self.is_playing = False
        self.is_paused = False
        self._closing = False
        self._playback_id = 0
        self._stop_event = threading.Event()
        self._fetch_seq = 0
        self._search_after_id = None
        self._stats_after_id = None

        self.tempo = 0.15
        self.pitch_shift = 0
        self.roll_ms = 3
        self.countdown_secs = 1
        self.loop_enabled = False
        self.humanize_enabled = False
        self.from_cursor_enabled = False
        self.allow_alt_tab = False
        self.favs_only = False

        self.midi_events = None
        self.midi_sheet_text = None
        self.midi_base_tempo = 0.15

        self.current_results = []
        self.selected_song = None
        self._piano_items = {}
        self._active_piano_chars = set()
        self._settings_win = None
        self._settings_refresh_badges = None
        self._settings_restyle = None
        self._bubble = None
        self._comboboxes = []

        self._build_ui()
        self._apply_theme()
        self._apply_resize_policy()
        self._draw_piano_roll()

        threading.Thread(target=self._hotkey_listener, daemon=True).start()
        threading.Thread(target=self._init_data_async, args=(False,), daemon=True).start()

        if not self.settings.get("hide_startup_popup", False):
            self.root.after(450, self._show_startup_bubble)

    def _apply_resize_policy(self):
        if self.settings.get("unrestricted_resize", False):
            self.root.minsize(1, 1)
        else:
            self.root.minsize(520, 680)
            self.root.update_idletasks()
            w = self.root.winfo_width()
            h = self.root.winfo_height()
            if w < 520 or h < 680:
                nw = max(520, w)
                nh = max(680, h)
                self.root.geometry(f"{nw}x{nh}")

    @staticmethod
    def _style_combobox_popdown(cb, t):
        try:
            pop = cb.tk.call("ttk::combobox::PopdownWindow", cb)
            lb = f"{pop}.f.l"
            cb.tk.call(
                lb, "configure",
                "-background", t["input_bg"],
                "-foreground", t["fg"],
                "-selectbackground", t["sel_bg"],
                "-selectforeground", t["sel_fg"],
            )
        except Exception:
            pass

    def _apply_theme(self):
        t = self.settings.get_theme()
        self.root.configure(bg=t["bg"])

        style = ttk.Style()
        style.theme_use('clam')

        style.configure("TFrame", background=t["bg"])
        style.configure("Card.TFrame", background=t["card"], relief="solid", borderwidth=1, bordercolor=t["border"])

        style.configure("TLabel", background=t["bg"], foreground=t["fg"], font=("Segoe UI", 9))
        style.configure("Card.TLabel", background=t["card"], foreground=t["fg"], font=("Segoe UI", 9))
        style.configure("MutedCard.TLabel", background=t["card"], foreground=t["muted"], font=("Consolas", 8))
        style.configure("Header.TLabel", background=t["bg"], foreground=t["fg"], font=("Segoe UI", 9, "bold"))
        style.configure("Status.TLabel", background=t["bg"], foreground=t["muted"], font=("Consolas", 8))

        style.configure(
            "Card.TCheckbutton",
            background=t["card"],
            foreground=t["fg"],
            font=("Segoe UI", 8),
            indicatorbackground=t["input_bg"],
            indicatorforeground=t["action_fg"],
            indicatorsize=13,
        )
        style.map(
            "Card.TCheckbutton",
            background=[("active", t["card"])],
            foreground=[("active", t["accent"])],
            indicatorbackground=[("selected", t["action_bg"]), ("!selected", t["input_bg"])],
            indicatorforeground=[("selected", t["action_fg"])],
        )

        style.configure(
            "TCheckbutton",
            background=t["bg"],
            foreground=t["fg"],
            font=("Segoe UI", 8),
            indicatorbackground=t["input_bg"],
            indicatorforeground=t["action_fg"],
            indicatorsize=13,
        )
        style.map(
            "TCheckbutton",
            background=[("active", t["bg"])],
            foreground=[("active", t["accent"])],
            indicatorbackground=[("selected", t["action_bg"]), ("!selected", t["input_bg"])],
            indicatorforeground=[("selected", t["action_fg"])],
        )

        style.configure(
            "TButton",
            background=t["btn_bg"],
            foreground=t["btn_fg"],
            borderwidth=1,
            bordercolor=t["border"],
            font=("Segoe UI", 8, "bold"),
            padding=(6, 3),
        )
        style.map(
            "TButton",
            background=[("active", t["btn_active_bg"]), ("disabled", t["btn_disabled_bg"])],
            foreground=[("active", t["btn_active_fg"]), ("disabled", t["btn_disabled_fg"])],
        )

        style.configure(
            "Action.TButton",
            background=t["action_bg"],
            foreground=t["action_fg"],
            font=("Segoe UI", 9, "bold"),
            padding=(10, 4),
        )
        style.map(
            "Action.TButton",
            background=[("active", t["action_active_bg"])],
            foreground=[("active", t["action_fg"])],
        )

        style.configure(
            "ActiveToggle.TButton",
            background=t["action_bg"],
            foreground=t["action_fg"],
            font=("Segoe UI", 8, "bold"),
            padding=(6, 3),
        )
        style.map(
            "ActiveToggle.TButton",
            background=[("active", t["action_active_bg"])],
            foreground=[("active", t["action_fg"])],
        )

        style.configure(
            "Dark.Horizontal.TProgressbar",
            troughcolor=t["trough"],
            background=t["action_bg"],
            bordercolor=t["border"],
            lightcolor=t["action_bg"],
            darkcolor=t["action_bg"],
            thickness=6,
        )

        style.configure(
            "Dark.TCombobox",
            fieldbackground=t["input_bg"],
            background=t["btn_bg"],
            foreground=t["fg"],
            arrowcolor=t["fg"],
            bordercolor=t["border"],
            padding=2,
        )
        style.map(
            "Dark.TCombobox",
            fieldbackground=[("readonly", t["input_bg"])],
            foreground=[("readonly", t["fg"])],
            background=[("readonly", t["btn_bg"])],
        )

        self.root.option_add("*TCombobox*Listbox.background", t["input_bg"])
        self.root.option_add("*TCombobox*Listbox.foreground", t["fg"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", t["sel_bg"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", t["sel_fg"])

        for cb in list(self._comboboxes):
            if cb.winfo_exists():
                self._style_combobox_popdown(cb, t)

        # Update raw tk widgets directly
        self.search_entry.configure(
            bg=t["input_bg"], fg=t["fg"], insertbackground=t["fg"],
            highlightbackground=t["border"], highlightcolor=t["accent"], highlightthickness=1, bd=0,
        )
        self.bpm_entry.configure(
            bg=t["input_bg"], fg=t["fg"], insertbackground=t["fg"],
            highlightbackground=t["border"], highlightcolor=t["accent"], highlightthickness=1, bd=0,
        )
        self.listbox.configure(
            bg=t["list_bg"], fg=t["fg"],
            selectbackground=t["sel_bg"], selectforeground=t["sel_fg"],
            highlightbackground=t["border"], highlightcolor=t["border"], highlightthickness=1, bd=0,
        )
        self.sheet_box.configure(
            bg=t["list_bg"], fg=t["fg"], insertbackground=t["fg"],
            highlightbackground=t["border"], highlightcolor=t["accent"], highlightthickness=1, bd=0,
        )
        self.sheet_box.tag_configure("active", background=t["highlight_bg"], foreground=t["highlight_fg"])
        self.piano_canvas.configure(bg=t["bg"], highlightbackground=t["border"])
        for sb in (self.list_scrollbar, self.sh_scroll):
            sb.configure(bg=t["scroll_bg"], troughcolor=t["scroll_trough"], activebackground=t["scroll_active"])

        if self.admin_warn_label is not None:
            self.admin_warn_label.configure(foreground=t["warn"])
        self.hotkey_label.configure(foreground=t["danger"])
        self.mode_badge.configure(foreground=t["accent"])

        self._draw_piano_roll()

        if self._settings_restyle is not None:
            self._settings_restyle(t)
        if self._bubble is not None and self._bubble.exists():
            self._bubble.restyle()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        # ---- Top Bar ----
        top_bar = ttk.Frame(main)
        top_bar.pack(fill=tk.X, pady=(0, 6))

        self.topmost_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(top_bar, text="Top", variable=self.topmost_var, command=self._toggle_topmost).pack(side=tk.LEFT)

        self.alttab_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(top_bar, text="Alt+Tab", variable=self.alttab_var, command=self._sync_flags).pack(side=tk.LEFT, padx=(6, 0))

        self.admin_warn_label = None
        if not is_admin():
            self.admin_warn_label = ttk.Label(top_bar, text="NO ADMIN", font=("Consolas", 8, "bold"))
            self.admin_warn_label.pack(side=tk.LEFT, padx=(6, 0))

        self.settings_btn = ttk.Button(top_bar, text="⚙ Settings", command=self._open_settings_dialog)
        self.settings_btn.pack(side=tk.RIGHT, padx=(6, 0))

        self.hotkey_label = ttk.Label(top_bar, text="F6 Play | F7 Pause | F8 STOP | F9/10 Spd", font=("Consolas", 8, "bold"))
        self.hotkey_label.pack(side=tk.RIGHT)

        # ---- Search Header ----
        s_hdr = ttk.Frame(main)
        s_hdr.pack(fill=tk.X, pady=(2, 2))
        ttk.Label(s_hdr, text="SEARCH MUSIC / TAGS", style="Header.TLabel").pack(side=tk.LEFT)
        self.count_label = ttk.Label(s_hdr, text="0 songs", style="Status.TLabel")
        self.count_label.pack(side=tk.RIGHT)

        search_row = ttk.Frame(main)
        search_row.pack(fill=tk.X, pady=(0, 5))

        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', self._on_search_debounced)

        self.search_entry = tk.Entry(search_row, textvariable=self.search_var, font=("Segoe UI", 10))
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4, padx=(0, 4))

        self.favs_filter_btn = ttk.Button(search_row, text="★ Favs", width=7, command=self._toggle_favs_filter)
        self.favs_filter_btn.pack(side=tk.LEFT, padx=(0, 4))

        self.refresh_btn = ttk.Button(search_row, text="↻", width=3, command=self._force_refresh_catalog)
        self.refresh_btn.pack(side=tk.LEFT)

        # ---- Catalog List ----
        list_container = ttk.Frame(main)
        list_container.pack(fill=tk.BOTH, expand=True, pady=(0, 6))

        self.list_scrollbar = tk.Scrollbar(list_container, bd=0)
        self.list_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.listbox = tk.Listbox(
            list_container, height=8,
            font=("Consolas", 9), activestyle="none",
            yscrollcommand=self.list_scrollbar.set,
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.list_scrollbar.config(command=self.listbox.yview)
        self.listbox.bind('<<ListboxSelect>>', self._on_select_song)

        # ---- Live 61-Key Piano Roll ----
        self.piano_canvas = tk.Canvas(main, height=44, highlightthickness=1, bd=0)
        self.piano_canvas.pack(fill=tk.X, pady=(0, 6))
        self.piano_canvas.bind("<Configure>", lambda e: self._draw_piano_roll())

        # ---- Control Card ----
        ctrl = ttk.Frame(main, style="Card.TFrame", padding=8)
        ctrl.pack(fill=tk.X, pady=(0, 6))

        r1 = ttk.Frame(ctrl, style="Card.TFrame")
        r1.pack(fill=tk.X, pady=(0, 5))

        self.play_btn = ttk.Button(r1, text="▶ PLAY", style="Action.TButton", command=self.toggle_play)
        self.play_btn.pack(side=tk.LEFT, padx=(0, 5))

        self.pause_btn = ttk.Button(r1, text="⏸ PAUSE", command=self.toggle_pause)
        self.pause_btn.pack(side=tk.LEFT, padx=(0, 8))

        ttk.Label(r1, text="Step:", style="Card.TLabel").pack(side=tk.LEFT)
        self.tempo_label = ttk.Label(r1, text=f"{self.tempo:.2f}s", style="Card.TLabel", font=("Consolas", 9, "bold"), width=5)
        self.tempo_label.pack(side=tk.LEFT, padx=(2, 2))
        ttk.Button(r1, text="-", width=2, command=lambda: self.adjust_tempo(-0.02)).pack(side=tk.LEFT, padx=1)
        ttk.Button(r1, text="+", width=2, command=lambda: self.adjust_tempo(0.02)).pack(side=tk.LEFT, padx=(1, 8))

        ttk.Label(r1, text="BPM:", style="Card.TLabel").pack(side=tk.LEFT)
        self.bpm_var = tk.StringVar(value="200")
        self.bpm_entry = tk.Entry(r1, textvariable=self.bpm_var, width=4, font=("Consolas", 9), justify=tk.CENTER)
        self.bpm_entry.pack(side=tk.LEFT, padx=3)
        self.bpm_entry.bind("<Return>", lambda e: self._apply_bpm())

        self.bpm_div_var = tk.StringVar(value="1/8")
        div_cb = ttk.Combobox(
            r1, textvariable=self.bpm_div_var, values=("1/4", "1/8", "1/16"),
            width=4, state="readonly", style="Dark.TCombobox", font=("Consolas", 8),
        )
        div_cb.pack(side=tk.LEFT, padx=(0, 3))
        self._comboboxes.append(div_cb)
        ttk.Button(r1, text="Set", width=4, command=self._apply_bpm).pack(side=tk.LEFT)

        r2 = ttk.Frame(ctrl, style="Card.TFrame")
        r2.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(r2, text="Transpose:", style="Card.TLabel").pack(side=tk.LEFT)
        self.pitch_label = ttk.Label(r2, text="+0 st", style="Card.TLabel", font=("Consolas", 9, "bold"), width=6)
        self.pitch_label.pack(side=tk.LEFT, padx=(4, 2))

        ttk.Button(r2, text="♭-1", width=4, command=lambda: self.adjust_pitch(-1)).pack(side=tk.LEFT, padx=1)
        ttk.Button(r2, text="⟲", width=3, command=lambda: self.adjust_pitch(0, reset=True)).pack(side=tk.LEFT, padx=1)
        ttk.Button(r2, text="♯+1", width=4, command=lambda: self.adjust_pitch(1)).pack(side=tk.LEFT, padx=1)
        ttk.Button(r2, text="Auto", width=5, command=self.auto_transpose).pack(side=tk.LEFT, padx=(2, 10))

        ttk.Label(r2, text="Roll:", style="Card.TLabel").pack(side=tk.RIGHT, padx=(2, 0))
        self.roll_var = tk.StringVar(value="3ms")
        roll_cb = ttk.Combobox(
            r2, textvariable=self.roll_var, values=("0ms", "3ms", "6ms", "10ms"),
            width=5, state="readonly", style="Dark.TCombobox", font=("Consolas", 8),
        )
        roll_cb.pack(side=tk.RIGHT, padx=(2, 8))
        roll_cb.bind("<<ComboboxSelected>>", lambda e: self._sync_flags())
        self._comboboxes.append(roll_cb)

        ttk.Label(r2, text="Delay:", style="Card.TLabel").pack(side=tk.RIGHT)
        self.countdown_var = tk.StringVar(value="1s")
        cd_cb = ttk.Combobox(
            r2, textvariable=self.countdown_var, values=("0s", "1s", "2s", "3s"),
            width=3, state="readonly", style="Dark.TCombobox", font=("Consolas", 8),
        )
        cd_cb.pack(side=tk.RIGHT, padx=(2, 8))
        cd_cb.bind("<<ComboboxSelected>>", lambda e: self._sync_flags())
        self._comboboxes.append(cd_cb)

        r3 = ttk.Frame(ctrl, style="Card.TFrame")
        r3.pack(fill=tk.X)

        self.cursor_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(r3, text="From Cursor", variable=self.cursor_var, style="Card.TCheckbutton", command=self._sync_flags).pack(side=tk.LEFT, padx=(0, 8))

        self.loop_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(r3, text="Loop", variable=self.loop_var, style="Card.TCheckbutton", command=self._sync_flags).pack(side=tk.LEFT, padx=(0, 8))

        self.humanize_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(r3, text="Humanize", variable=self.humanize_var, style="Card.TCheckbutton", command=self._sync_flags).pack(side=tk.LEFT)

        ttk.Button(r3, text="MIDI", width=5, command=self._import_midi).pack(side=tk.RIGHT, padx=(2, 0))
        ttk.Button(r3, text="Save", width=5, command=self._save_txt_sheet).pack(side=tk.RIGHT, padx=2)
        ttk.Button(r3, text="Load", width=5, command=self._load_txt_sheet).pack(side=tk.RIGHT, padx=2)
        self.fav_btn = ttk.Button(r3, text="☆ Fav", width=6, command=self._toggle_current_favorite)
        self.fav_btn.pack(side=tk.RIGHT, padx=(2, 6))

        # ---- Progress & Sheet Stats ----
        p_row = ttk.Frame(main)
        p_row.pack(fill=tk.X, pady=(0, 2))
        self.time_label = ttk.Label(p_row, text="00:00 / 00:00", style="Status.TLabel")
        self.time_label.pack(side=tk.LEFT)
        self.sheet_stats_label = ttk.Label(p_row, text="0 notes", style="Status.TLabel")
        self.sheet_stats_label.pack(side=tk.RIGHT)

        self.progress = ttk.Progressbar(main, style="Dark.Horizontal.TProgressbar", mode="determinate", maximum=100)
        self.progress.pack(fill=tk.X, pady=(0, 5))

        # ---- Sheet Editor ----
        sh_hdr = ttk.Frame(main)
        sh_hdr.pack(fill=tk.X, pady=(0, 2))
        ttk.Label(sh_hdr, text="SHEET NOTATION AREA", style="Header.TLabel").pack(side=tk.LEFT)
        self.mode_badge = ttk.Label(sh_hdr, text="", font=("Consolas", 8, "bold"))
        self.mode_badge.pack(side=tk.RIGHT)

        sheet_frame = ttk.Frame(main)
        sheet_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))

        self.sh_scroll = tk.Scrollbar(sheet_frame, bd=0)
        self.sh_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.sheet_box = tk.Text(
            sheet_frame, height=9,
            font=("Consolas", 9), wrap=tk.WORD,
            yscrollcommand=self.sh_scroll.set,
        )
        self.sheet_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.sh_scroll.config(command=self.sheet_box.yview)
        self.sheet_box.bind("<KeyRelease>", self._on_sheet_edited)

        # ---- Status Bar ----
        self.status_var = tk.StringVar(value="Initializing catalog...")
        ttk.Label(main, textvariable=self.status_var, style="Status.TLabel").pack(anchor=tk.W)

    # =============================================================
    # STARTUP CALLOUT BUBBLE POINTING TO SETTINGS
    # =============================================================

    def _show_startup_bubble(self):
        if self._closing:
            return
        if self._bubble is not None and self._bubble.exists():
            self._bubble.reposition(force=True)
            return
        self._bubble = SettingsCalloutBubble(self)

    def _dismiss_bubble(self):
        if self._bubble is not None:
            self._bubble.destroy()

    # =============================================================
    # LIVE CATALOG / SETTINGS SYNC CALLBACK
    # =============================================================

    def _on_catalog_changed(self):
        if self._closing:
            return

        def ui_update():
            self._run_search()
            if self._settings_refresh_badges is not None:
                self._settings_refresh_badges()

        self.root.after(0, ui_update)

    # =============================================================
    # SETTINGS DIALOG
    # =============================================================

    def _open_settings_dialog(self):
        # Always dismiss the startup bubble once Settings is opened
        self._dismiss_bubble()

        if self._settings_win is not None and self._settings_win.winfo_exists():
            self._settings_win.lift()
            self._settings_win.focus_force()
            if self._settings_refresh_badges is not None:
                self._settings_refresh_badges()
            return

        t = self.settings.get_theme()
        win = tk.Toplevel(self.root)
        self._settings_win = win
        win.title("Settings")
        win.configure(bg=t["bg"])
        win.geometry("490x620")
        win.minsize(440, 540)
        win.attributes("-topmost", self.topmost_var.get())
        win.transient(self.root)

        ico_file = resource_path("my_icon.ico")
        if os.path.exists(ico_file):
            try:
                win.iconbitmap(ico_file)
            except Exception:
                pass

        outer = ttk.Frame(win, padding=14)
        outer.pack(fill=tk.BOTH, expand=True)

        ttk.Label(outer, text="SETTINGS", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W, pady=(0, 8))

        # ---- Appearance & Window ----
        app_card = ttk.Frame(outer, style="Card.TFrame", padding=10)
        app_card.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(app_card, text="APPEARANCE & WINDOW", style="Card.TLabel", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 6))

        theme_row = ttk.Frame(app_card, style="Card.TFrame")
        theme_row.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(theme_row, text="Theme:", style="Card.TLabel").pack(side=tk.LEFT)
        theme_var = tk.StringVar(value=self.settings.get("theme", "Obsidian (Default)"))
        theme_cb = ttk.Combobox(
            theme_row, textvariable=theme_var, values=list(THEMES.keys()),
            state="readonly", style="Dark.TCombobox", width=22,
        )
        theme_cb.pack(side=tk.RIGHT)
        self._comboboxes.append(theme_cb)

        def on_theme_change(event=None):
            self.settings.set("theme", theme_var.get())
            self._apply_theme()

        theme_cb.bind("<<ComboboxSelected>>", on_theme_change)

        resize_var = tk.BooleanVar(value=self.settings.get("unrestricted_resize", False))

        def on_resize_toggle():
            self.settings.set("unrestricted_resize", resize_var.get())
            self._apply_resize_policy()
            state_txt = "No-limit resizing enabled" if resize_var.get() else "Minimum window size restored (520×680)"
            self._update_status(state_txt)

        ttk.Checkbutton(
            app_card,
            text="Allow unrestricted window resizing (no minimum size limit)",
            variable=resize_var,
            style="Card.TCheckbutton",
            command=on_resize_toggle,
        ).pack(anchor=tk.W)

        # ---- Providers ----
        prov_card = ttk.Frame(outer, style="Card.TFrame", padding=10)
        prov_card.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(prov_card, text="SHEET PROVIDERS (min 1 enabled — applies immediately)", style="Card.TLabel", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 6))

        prov_vars = {}
        prov_badges = {}
        current_provs = self.settings.get("providers", {})

        def make_prov_handler(pkey):
            def handler():
                active_count = sum(1 for p in ALL_PROVIDERS if prov_vars[p].get())
                if active_count == 0:
                    prov_vars[pkey].set(True)
                    messagebox.showwarning("Providers", "At least one provider must remain enabled.", parent=win)
                    return
                updated = {p: prov_vars[p].get() for p in ALL_PROVIDERS}
                self.settings.set("providers", updated)
                if updated[pkey]:
                    self.pipeline.clear_origin_errors([f"sitemap:{pkey}"])
                self.pipeline.ensure_active_origins_async(self._update_status, on_update_cb=self._on_catalog_changed)
                refresh_badges()
            return handler

        for p in ALL_PROVIDERS:
            row = ttk.Frame(prov_card, style="Card.TFrame")
            row.pack(fill=tk.X, pady=1)
            v = tk.BooleanVar(value=current_provs.get(p, True))
            prov_vars[p] = v
            ttk.Checkbutton(
                row,
                text=PROVIDER_LABELS[p],
                variable=v,
                style="Card.TCheckbutton",
                command=make_prov_handler(p),
            ).pack(side=tk.LEFT)
            b = ttk.Label(row, text="", style="MutedCard.TLabel")
            b.pack(side=tk.RIGHT)
            prov_badges[p] = b

        # ---- Essentials & Index Links ----
        ess_card = ttk.Frame(outer, style="Card.TFrame", padding=10)
        ess_card.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        ttk.Label(ess_card, text="ESSENTIALS & SEARCH INDEX LINKS (applies immediately)", style="Card.TLabel", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 6))

        core_row = ttk.Frame(ess_card, style="Card.TFrame")
        core_row.pack(fill=tk.X, pady=1)
        core_var = tk.BooleanVar(value=self.settings.get("enable_core_github_index", True))
        core_badge = ttk.Label(core_row, text="", style="MutedCard.TLabel")

        imp_row = ttk.Frame(ess_card, style="Card.TFrame")
        imp_row.pack(fill=tk.X, pady=1)
        improved_var = tk.BooleanVar(value=self.settings.get("enable_improved_index", False))
        imp_badge = ttk.Label(imp_row, text="", style="MutedCard.TLabel")

        def on_index_toggle(origin_key, is_on):
            self.settings.set("enable_core_github_index", core_var.get())
            self.settings.set("enable_improved_index", improved_var.get())
            if is_on:
                self.pipeline.clear_origin_errors([origin_key])
            # Immediately rebuild active view + auto-download newly enabled unfetched index
            self.pipeline.ensure_active_origins_async(self._update_status, on_update_cb=self._on_catalog_changed)
            refresh_badges()

        ttk.Checkbutton(
            core_row,
            text="Core GitHub Indexes (piano_sheets.txt – 4)",
            variable=core_var,
            style="Card.TCheckbutton",
            command=lambda: on_index_toggle("core_github", core_var.get()),
        ).pack(side=tk.LEFT)
        core_badge.pack(side=tk.RIGHT)

        ttk.Checkbutton(
            imp_row,
            text="Improved Index Links (piano_upgrade 1to4.txt)",
            variable=improved_var,
            style="Card.TCheckbutton",
            command=lambda: on_index_toggle("improved_github", improved_var.get()),
        ).pack(side=tk.LEFT)
        imp_badge.pack(side=tk.RIGHT)

        custom_hdr = ttk.Frame(ess_card, style="Card.TFrame")
        custom_hdr.pack(fill=tk.X, pady=(8, 3))
        ttk.Label(custom_hdr, text="Extra custom raw index URLs (one per line):", style="Card.TLabel").pack(side=tk.LEFT)
        custom_badge = ttk.Label(custom_hdr, text="", style="MutedCard.TLabel")
        custom_badge.pack(side=tk.RIGHT)

        custom_box = tk.Text(
            ess_card, height=4,
            bg=t["input_bg"], fg=t["fg"], insertbackground=t["fg"],
            highlightbackground=t["border"], highlightcolor=t["accent"], highlightthickness=1, bd=0,
            font=("Consolas", 8), wrap=tk.NONE,
        )
        custom_box.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        existing_urls = self.settings.get("custom_index_urls", [])
        if existing_urls:
            custom_box.insert("1.0", "\n".join(existing_urls))

        def apply_custom_urls(sync_now=True):
            lines = [ln.strip() for ln in custom_box.get("1.0", "end-1c").splitlines()]
            valid = []
            seen = set()
            for ln in lines:
                if (ln.startswith("http://") or ln.startswith("https://")) and ln not in seen:
                    seen.add(ln)
                    valid.append(ln)
            prev = list(self.settings.get("custom_index_urls", []))
            self.settings.set("custom_index_urls", valid)
            if sync_now or valid != prev:
                new_origins = [f"custom:{u}" for u in valid if u not in prev]
                if new_origins:
                    self.pipeline.clear_origin_errors(new_origins)
                self.pipeline.ensure_active_origins_async(self._update_status, on_update_cb=self._on_catalog_changed)
                refresh_badges()

        def force_redownload_all():
            core_var_val = core_var.get()
            imp_var_val = improved_var.get()
            self.settings.set("enable_core_github_index", core_var_val)
            self.settings.set("enable_improved_index", imp_var_val)
            apply_custom_urls(sync_now=False)

            dl_btn.config(state=tk.DISABLED)
            ess_status.config(text="Re-downloading all...")

            def task():
                self.pipeline.init_catalog_async(self._update_status, force_refresh=True, on_update_cb=self._on_catalog_changed)

                def done():
                    if win.winfo_exists():
                        dl_btn.config(state=tk.NORMAL)
                        ess_status.config(text="Sync complete")
                        refresh_badges()

                self.root.after(0, done)

            threading.Thread(target=task, daemon=True).start()

        dl_row = ttk.Frame(ess_card, style="Card.TFrame")
        dl_row.pack(fill=tk.X)
        ttk.Button(dl_row, text="Apply & Sync URLs", command=lambda: apply_custom_urls(sync_now=True)).pack(side=tk.LEFT, padx=(0, 6))
        dl_btn = ttk.Button(dl_row, text="↻ Force Re-Download All", style="Action.TButton", command=force_redownload_all)
        dl_btn.pack(side=tk.LEFT)
        ess_status = ttk.Label(dl_row, text="", style="MutedCard.TLabel")
        ess_status.pack(side=tk.RIGHT)

        def badge_state(origin_key: str, enabled: bool, counts: dict, theme: dict):
            if not enabled:
                return "Disabled", theme["muted"]
            if self.pipeline.is_origin_syncing(origin_key):
                return "Syncing...", theme["accent"]
            err = self.pipeline.get_origin_error(origin_key)
            if err:
                return f"✗ {err}", theme["danger"]
            if self.pipeline.is_origin_fetched(origin_key):
                return f"✓ {counts.get(origin_key, 0)} songs", theme["ok"]
            return "Queued...", theme["warn"]

        def refresh_badges():
            if not win.winfo_exists():
                return
            th = self.settings.get_theme()
            counts = self.pipeline.get_origin_counts()
            for p in ALL_PROVIDERS:
                txt, col = badge_state(f"sitemap:{p}", prov_vars[p].get(), counts, th)
                prov_badges[p].config(text=txt, foreground=col)

            txt, col = badge_state("core_github", core_var.get(), counts, th)
            core_badge.config(text=txt, foreground=col)

            txt, col = badge_state("improved_github", improved_var.get(), counts, th)
            imp_badge.config(text=txt, foreground=col)

            urls = self.settings.get("custom_index_urls", [])
            if not urls:
                custom_badge.config(text="0 URLs", foreground=th["muted"])
            else:
                syncing = sum(1 for u in urls if self.pipeline.is_origin_syncing(f"custom:{u}"))
                failed = sum(1 for u in urls if self.pipeline.get_origin_error(f"custom:{u}"))
                total_c = sum(counts.get(f"custom:{u}", 0) for u in urls)
                if syncing:
                    custom_badge.config(text=f"Syncing ({syncing})...", foreground=th["accent"])
                elif failed:
                    custom_badge.config(text=f"✗ {failed} failed", foreground=th["danger"])
                else:
                    custom_badge.config(text=f"✓ {len(urls)} URL(s), {total_c}", foreground=th["ok"])

        def restyle_dialog(th):
            if not win.winfo_exists():
                return
            win.configure(bg=th["bg"])
            custom_box.configure(
                bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"],
                highlightbackground=th["border"], highlightcolor=th["accent"],
            )
            refresh_badges()

        self._settings_refresh_badges = refresh_badges
        self._settings_restyle = restyle_dialog
        refresh_badges()

        # ---- Startup Bubble Option ----
        tip_row = ttk.Frame(outer)
        tip_row.pack(fill=tk.X, pady=(0, 8))
        popup_var = tk.BooleanVar(value=self.settings.get("hide_startup_popup", False))
        ttk.Checkbutton(
            tip_row,
            text="Don't show the startup bubble again",
            variable=popup_var,
            command=lambda: self.settings.set("hide_startup_popup", popup_var.get()),
        ).pack(side=tk.LEFT)
        ttk.Button(tip_row, text="Preview Bubble", command=lambda: (close_settings(), self.root.after(150, self._show_startup_bubble))).pack(side=tk.RIGHT)

        def close_settings():
            apply_custom_urls(sync_now=False)
            self._settings_refresh_badges = None
            self._settings_restyle = None
            if theme_cb in self._comboboxes:
                self._comboboxes.remove(theme_cb)
            if win.winfo_exists():
                win.destroy()

        footer = ttk.Frame(outer)
        footer.pack(fill=tk.X)
        ttk.Button(footer, text="Close", style="Action.TButton", command=close_settings).pack(side=tk.RIGHT)
        win.protocol("WM_DELETE_WINDOW", close_settings)

    # =============================================================
    # MINI 61-KEY PIANO ROLL
    # =============================================================

    def _draw_piano_roll(self):
        t = self.settings.get_theme()
        c = self.piano_canvas
        c.delete("all")
        self._piano_items.clear()
        self._active_piano_chars.clear()

        w = max(300, c.winfo_width())
        h = max(36, c.winfo_height())
        num_white = 36
        ww = w / num_white
        bw = ww * 0.62
        bh = h * 0.60

        w_idx = 0
        white_positions = {}
        for i, ch in enumerate(PIANO_KEY_MAP):
            if (i % 12) not in BLACK_SEMITONES:
                x0 = w_idx * ww
                x1 = x0 + ww
                item = c.create_rectangle(x0, 0, x1, h, fill=t["white_key"], outline=t["white_key_outline"], width=1)
                self._piano_items[ch] = (item, False)
                white_positions[i] = x1
                w_idx += 1

        for i, ch in enumerate(PIANO_KEY_MAP):
            if (i % 12) in BLACK_SEMITONES:
                center = white_positions[i - 1]
                x0 = center - bw / 2
                x1 = center + bw / 2
                item = c.create_rectangle(x0, 0, x1, bh, fill=t["black_key"], outline=t["black_key_outline"], width=1)
                self._piano_items[ch] = (item, True)

    def _light_piano_keys(self, chars):
        t = self.settings.get_theme()
        new_set = set(chars)
        for ch in self._active_piano_chars - new_set:
            if ch in self._piano_items:
                item, is_black = self._piano_items[ch]
                self.piano_canvas.itemconfig(item, fill=t["black_key"] if is_black else t["white_key"])
        for ch in new_set - self._active_piano_chars:
            if ch in self._piano_items:
                item, is_black = self._piano_items[ch]
                self.piano_canvas.itemconfig(item, fill=t["active_black"] if is_black else t["active_white"])
        self._active_piano_chars = new_set

    # =============================================================
    # HOTKEYS & SETTINGS SYNC
    # =============================================================

    def _hotkey_listener(self):
        prev = {vk: False for vk in (VK_F6, VK_F7, VK_F8, VK_F9, VK_F10)}
        while not self._closing:
            for vk in prev:
                down = bool(user32.GetAsyncKeyState(vk) & 0x8000)
                if down and not prev[vk]:
                    if vk == VK_F8:
                        self._stop_event.set()
                        self.driver.release_all()
                        if self.is_playing:
                            self.root.after(0, lambda: self.stop_playback("Emergency Stop (F8)"))
                    elif vk == VK_F6:
                        self.root.after(0, self.toggle_play)
                    elif vk == VK_F7:
                        self.root.after(0, self.toggle_pause)
                    elif vk == VK_F9:
                        self.root.after(0, lambda: self.adjust_tempo(0.02))
                    elif vk == VK_F10:
                        self.root.after(0, lambda: self.adjust_tempo(-0.02))
                prev[vk] = down
            time.sleep(0.03)

    def _sync_flags(self):
        self.loop_enabled = self.loop_var.get()
        self.humanize_enabled = self.humanize_var.get()
        self.from_cursor_enabled = self.cursor_var.get()
        self.allow_alt_tab = self.alttab_var.get()
        try:
            self.countdown_secs = int(self.countdown_var.get().replace("s", ""))
        except ValueError:
            self.countdown_secs = 1
        try:
            self.roll_ms = int(self.roll_var.get().replace("ms", ""))
        except ValueError:
            self.roll_ms = 3

    def _toggle_topmost(self):
        top = self.topmost_var.get()
        self.root.attributes("-topmost", top)
        if self._settings_win is not None and self._settings_win.winfo_exists():
            self._settings_win.attributes("-topmost", top)
        if self._bubble is not None and self._bubble.exists():
            self._bubble.set_topmost(top)

    def _update_status(self, text: str):
        if not self._closing:
            self.root.after(0, lambda t=text: self.status_var.set(t))

    def _on_close(self):
        self._closing = True
        self._playback_id += 1
        self._stop_event.set()
        self._dismiss_bubble()
        self.driver.release_all()
        self.root.destroy()

    # =============================================================
    # CATALOG, SEARCH, FAVORITES
    # =============================================================

    def _init_data_async(self, force_refresh: bool = False):
        self.pipeline.init_catalog_async(
            self._update_status,
            force_refresh=force_refresh,
            on_update_cb=self._on_catalog_changed,
        )

    def _force_refresh_catalog(self):
        self._update_status("Refreshing catalog from web...")
        threading.Thread(target=self._init_data_async, args=(True,), daemon=True).start()

    def _on_search_debounced(self, *args):
        if self._search_after_id is not None:
            self.root.after_cancel(self._search_after_id)
        self._search_after_id = self.root.after(120, self._run_search)

    def _run_search(self):
        self._search_after_id = None
        query = self.search_var.get()
        results = self.pipeline.search_fuzzy(query, favs_only=self.favs_only)
        self._populate_list(results)

    def _populate_list(self, items):
        self.current_results = items
        self.listbox.delete(0, tk.END)
        if items:
            with self.pipeline.lock:
                favs = set(self.pipeline.favorites)
            titles = [
                ("★ " if self.pipeline.song_id(it) in favs else "  ") + it["title"]
                for it in items
            ]
            self.listbox.insert(tk.END, *titles)
        self.count_label.config(text=f"{len(items)} songs")

    def _toggle_favs_filter(self):
        self.favs_only = not self.favs_only
        self.favs_filter_btn.config(style="ActiveToggle.TButton" if self.favs_only else "TButton")
        self._run_search()

    def _update_fav_button(self):
        if self.selected_song and self.pipeline.is_favorite(self.selected_song):
            self.fav_btn.config(text="★ Fav")
        else:
            self.fav_btn.config(text="☆ Fav")

    def _toggle_current_favorite(self):
        if not self.selected_song:
            return
        added = self.pipeline.toggle_favorite(self.selected_song)
        self._update_fav_button()
        self._run_search()
        self._update_status(f"{'Favorited' if added else 'Removed favorite'}: {self.selected_song['title']}")

    def _on_select_song(self, event):
        sel = self.listbox.curselection()
        if not sel:
            return
        item = self.current_results[sel[0]]
        self.selected_song = item
        self._update_fav_button()

        self._fetch_seq += 1
        seq = self._fetch_seq
        self._update_status(f"Fetching '{item['title']}'...")

        def load_task():
            sheet, origin = self.pipeline.fetch_sheet_content(item)
            if seq != self._fetch_seq:
                return
            if sheet:
                self.root.after(0, lambda: self._set_sheet_text(sheet, clear_midi=True))
                hint = self._detect_bpm_hint(sheet)
                extra = f" | ~{hint} BPM detected" if hint else ""
                self._update_status(f"Loaded: {item['title']} ({origin}){extra}")
            else:
                self._update_status(f"Could not load sheet: {item['title']}")

        threading.Thread(target=load_task, daemon=True).start()

    # =============================================================
    # SHEET EDITOR, STATS, TXT / MIDI IMPORT
    # =============================================================

    @staticmethod
    def _detect_bpm_hint(text: str):
        m = BPM_HINT_RE.search(text[:500])
        if m:
            for g in m.groups():
                if g:
                    val = int(g)
                    if 30 <= val <= 300:
                        return val
        return None

    def _set_sheet_text(self, text: str, clear_midi: bool = True):
        if clear_midi:
            self.midi_events = None
            self.midi_sheet_text = None
            self.mode_badge.config(text="")
        self.sheet_box.delete("1.0", tk.END)
        self.sheet_box.insert("1.0", text)
        self._clear_visuals()
        self._update_sheet_stats()

    def _on_sheet_edited(self, event=None):
        if self.midi_sheet_text is not None:
            current = self.sheet_box.get("1.0", "end-1c")
            if current != self.midi_sheet_text:
                self.midi_events = None
                self.midi_sheet_text = None
                self.mode_badge.config(text="")
        if self._stats_after_id is not None:
            self.root.after_cancel(self._stats_after_id)
        self._stats_after_id = self.root.after(200, self._update_sheet_stats)

    def _update_sheet_stats(self):
        self._stats_after_id = None
        text = self.sheet_box.get("1.0", "end-1c")

        if self.midi_events is not None and text == self.midi_sheet_text:
            scale = self.tempo / self.midi_base_tempo
            total_dur = sum(ev['delay_before'] for ev in self.midi_events) * scale
            note_count = sum(len(ev['keys']) for ev in self.midi_events)
            idxs = [KEY_TO_INDEX[k] for ev in self.midi_events for k in ev['keys']]
        else:
            tokens = parse_sheet_string(text)
            total_dur = sum(token_delay_multiplier(t['type']) * self.tempo for t in tokens)
            idxs = []
            for t in tokens:
                if t['type'] in ('key', 'fast_key'):
                    idxs.append(KEY_TO_INDEX[t['key']])
                elif t['type'] == 'chord':
                    idxs.extend(KEY_TO_INDEX[k] for k in t['keys'])
            note_count = len(idxs)

        if idxs:
            shifted = [x + self.pitch_shift for x in idxs]
            clipped = sum(1 for x in shifted if x < 0 or x >= len(PIANO_KEY_MAP))
            lo = max(0, min(len(PIANO_KEY_MAP) - 1, min(shifted)))
            hi = max(0, min(len(PIANO_KEY_MAP) - 1, max(shifted)))
            rng = f"{key_index_to_note_name(lo)}–{key_index_to_note_name(hi)}"
            clip_txt = f" ({clipped} clipped)" if clipped else ""
            self.sheet_stats_label.config(text=f"{note_count} notes | {rng}{clip_txt}")
        else:
            self.sheet_stats_label.config(text="0 notes")

        if not self.is_playing:
            self.time_label.config(text=f"00:00 / {format_duration(total_dur)}")
            self.progress.config(value=0)

    def _load_txt_sheet(self):
        path = filedialog.askopenfilename(
            title="Open Piano Sheet",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            self.selected_song = None
            self._update_fav_button()
            self._set_sheet_text(content, clear_midi=True)
            self._update_status(f"Loaded file: {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Load Error", str(e))

    def _save_txt_sheet(self):
        content = self.sheet_box.get("1.0", "end-1c").strip()
        if not content:
            messagebox.showwarning("Warning", "Sheet area is empty!")
            return
        default_name = (self.selected_song["rawTitle"] if self.selected_song else "sheet") + ".txt"
        default_name = re.sub(r'[<>:"/\\|?*]', "", default_name)
        path = filedialog.asksaveasfilename(
            title="Save Piano Sheet",
            initialfile=default_name,
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            self._update_status(f"Saved: {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Save Error", str(e))

    def _import_midi(self):
        try:
            import mido  # noqa: F401
        except ImportError:
            messagebox.showinfo(
                "Optional Dependency Missing",
                "To import .mid files with exact millisecond timing, install mido:\n\n"
                "pip install mido",
            )
            return

        path = filedialog.askopenfilename(
            title="Import MIDI File",
            filetypes=[("MIDI files", "*.mid *.midi"), ("All files", "*.*")],
        )
        if not path:
            return

        self._update_status(f"Converting {os.path.basename(path)}...")

        def convert_task():
            try:
                vp_text, events = convert_midi_to_vp(path)
                if not events:
                    self._update_status("MIDI contains no playable notes.")
                    return

                def apply_midi():
                    self.selected_song = None
                    self._update_fav_button()
                    self.midi_events = events
                    self.midi_sheet_text = vp_text
                    self.midi_base_tempo = self.tempo
                    self.mode_badge.config(text="MIDI TIMING ACTIVE")
                    self._set_sheet_text(vp_text, clear_midi=False)
                    self._update_status(f"Imported MIDI: {os.path.basename(path)} ({len(events)} chords/notes)")

                self.root.after(0, apply_midi)
            except Exception as e:
                self._update_status(f"MIDI error: {e}")

        threading.Thread(target=convert_task, daemon=True).start()

    # =============================================================
    # TEMPO, BPM & TRANSPOSE
    # =============================================================

    def adjust_tempo(self, delta: float):
        self.tempo = round(max(0.02, min(0.80, self.tempo + delta)), 2)
        self.tempo_label.config(text=f"{self.tempo:.2f}s")
        div_map = {"1/4": 1, "1/8": 2, "1/16": 4}
        div = div_map.get(self.bpm_div_var.get(), 2)
        self.bpm_var.set(str(int(round(60.0 / (self.tempo * div)))))
        self._update_sheet_stats()

    def _apply_bpm(self):
        try:
            bpm = float(self.bpm_var.get().strip())
            if bpm <= 0:
                return
        except ValueError:
            return
        div_map = {"1/4": 1, "1/8": 2, "1/16": 4}
        div = div_map.get(self.bpm_div_var.get(), 2)
        new_tempo = 60.0 / (bpm * div)
        self.tempo = round(max(0.02, min(0.80, new_tempo)), 2)
        self.tempo_label.config(text=f"{self.tempo:.2f}s")
        self._update_sheet_stats()
        self._update_status(f"Tempo set: {bpm:.0f} BPM ({self.bpm_div_var.get()}) → {self.tempo:.2f}s/step")

    def adjust_pitch(self, delta: int, reset: bool = False):
        if reset:
            self.pitch_shift = 0
        else:
            self.pitch_shift = max(-12, min(12, self.pitch_shift + delta))
        self.pitch_label.config(text=f"{self.pitch_shift:+d} st")
        self._update_sheet_stats()

    def auto_transpose(self):
        text = self.sheet_box.get("1.0", "end-1c")
        if self.midi_events is not None and text == self.midi_sheet_text:
            idxs = [KEY_TO_INDEX[k] for ev in self.midi_events for k in ev['keys']]
        else:
            tokens = parse_sheet_string(text)
            idxs = []
            for t in tokens:
                if t['type'] in ('key', 'fast_key'):
                    idxs.append(KEY_TO_INDEX[t['key']])
                elif t['type'] == 'chord':
                    idxs.extend(KEY_TO_INDEX[k] for k in t['keys'])

        if not idxs:
            return

        best_shift = 0
        best_score = None
        for shift in range(-12, 13):
            clipped = sum(1 for x in idxs if x + shift < 0 or x + shift >= len(PIANO_KEY_MAP))
            blacks = sum(
                1 for x in idxs
                if (max(0, min(len(PIANO_KEY_MAP) - 1, x + shift)) % 12) in BLACK_SEMITONES
            )
            score = (clipped, blacks, abs(shift))
            if best_score is None or score < best_score:
                best_score = score
                best_shift = shift

        self.pitch_shift = best_shift
        self.pitch_label.config(text=f"{self.pitch_shift:+d} st")
        self._update_sheet_stats()
        self._update_status(f"Auto-transpose: {best_shift:+d} st ({best_score[1]} black keys, {best_score[0]} clipped)")

    def transpose_char(self, char: str) -> str:
        if self.pitch_shift == 0:
            return char
        idx = KEY_TO_INDEX.get(char)
        if idx is None:
            return char
        new_idx = max(0, min(len(PIANO_KEY_MAP) - 1, idx + self.pitch_shift))
        return PIANO_KEY_MAP[new_idx]

    # =============================================================
    # PLAYBACK ENGINE
    # =============================================================

    def _clear_visuals(self):
        self.sheet_box.tag_remove("active", "1.0", tk.END)
        self._light_piano_keys(())

    def _update_visual_step(self, run_id: int, start: int, end: int, chars, elapsed: float, total: float):
        if run_id != self._playback_id or not self.is_playing:
            return
        self.sheet_box.tag_remove("active", "1.0", tk.END)
        self.sheet_box.tag_add("active", f"1.0+{start}c", f"1.0+{end}c")
        self.sheet_box.see(f"1.0+{start}c")
        self._light_piano_keys(chars)

        pct = (elapsed / total * 100.0) if total > 0 else 0.0
        self.progress.config(value=min(100.0, pct))
        self.time_label.config(text=f"{format_duration(elapsed)} / {format_duration(total)}")

    def stop_playback(self, status_msg: str = "Status: Stopped"):
        self._playback_id += 1
        self._stop_event.set()
        self.is_playing = False
        self.is_paused = False
        self.driver.release_all()
        if not self._closing:
            self.root.after(0, lambda: self.play_btn.config(text="▶ PLAY"))
            self.root.after(0, lambda: self.pause_btn.config(text="⏸ PAUSE"))
            self.root.after(0, self._clear_visuals)
            self.root.after(0, lambda: self.status_var.set(status_msg))

    def _finish_playback(self, run_id: int):
        if run_id == self._playback_id:
            self.stop_playback("Status: Finished Playing")

    def toggle_play(self):
        if self.is_playing:
            self.stop_playback("Status: Stopped")
            return

        raw_text = self.sheet_box.get("1.0", "end-1c")
        if not raw_text.strip():
            messagebox.showwarning("Warning", "Sheet area is empty! Load a song or paste a sheet.")
            return

        self._sync_flags()
        cursor_offset = len(self.sheet_box.get("1.0", tk.INSERT)) if self.from_cursor_enabled else 0

        self._playback_id += 1
        run_id = self._playback_id
        stop_evt = threading.Event()
        self._stop_event = stop_evt

        self.is_playing = True
        self.is_paused = False
        self.play_btn.config(text="⏹ STOP")
        self.pause_btn.config(text="⏸ PAUSE")

        use_midi = (self.midi_events is not None and raw_text == self.midi_sheet_text)
        midi_snapshot = list(self.midi_events) if use_midi else None

        found = focus_roblox_or_alt_tab(allow_alt_tab=self.allow_alt_tab)
        if not found and not self.allow_alt_tab:
            self._update_status("Roblox window not found — focus Roblox manually!")
        else:
            self._update_status("Focused Roblox — starting...")

        threading.Thread(
            target=self._playback_worker,
            args=(raw_text, midi_snapshot, cursor_offset, run_id, stop_evt),
            daemon=True,
        ).start()

    def toggle_pause(self):
        if not self.is_playing:
            return
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.driver.release_all()
            self.pause_btn.config(text="▶ RESUME")
            self._update_status("Status: Paused")
        else:
            self.pause_btn.config(text="⏸ PAUSE")
            self._update_status("Status: Playing...")

    def _wait_paused(self, stop_evt: threading.Event):
        while self.is_paused and not stop_evt.is_set() and not self._closing:
            stop_evt.wait(0.04)

    def _wait_remaining(self, deadline: float, stop_evt: threading.Event):
        while not stop_evt.is_set() and not self._closing:
            if self.is_paused:
                self._wait_paused(stop_evt)
                return
            rem = deadline - time.perf_counter()
            if rem <= 0:
                return
            stop_evt.wait(min(rem, 0.05))

    def _playback_worker(self, raw_text: str, midi_events, cursor_offset: int, run_id: int, stop_evt: threading.Event):
        cd = self.countdown_secs
        for sec in range(cd, 0, -1):
            if stop_evt.is_set() or self._closing:
                return
            self._update_status(f"Starting in {sec}s... (F8 to cancel)")
            if stop_evt.wait(1.0):
                return
        if cd == 0 and stop_evt.wait(0.25):
            return

        self._update_status("Playing in Roblox (F6 Stop | F7 Pause | F8 Panic)")

        try:
            while not stop_evt.is_set() and not self._closing:
                if midi_events is not None:
                    self._run_midi_pass(midi_events, cursor_offset, run_id, stop_evt)
                else:
                    self._run_text_pass(raw_text, cursor_offset, run_id, stop_evt)

                if stop_evt.is_set() or self._closing or not self.loop_enabled:
                    break
                cursor_offset = 0
                if stop_evt.wait(0.4):
                    break
        finally:
            self.driver.release_all()
            if not stop_evt.is_set() and not self._closing and self._playback_id == run_id:
                self.root.after(0, lambda r=run_id: self._finish_playback(r))

    def _run_text_pass(self, raw_text: str, cursor_offset: int, run_id: int, stop_evt: threading.Event):
        tokens = parse_sheet_string(raw_text)
        if cursor_offset > 0:
            start_idx = next((idx for idx, t in enumerate(tokens) if t['start'] >= cursor_offset), 0)
            tokens = tokens[start_idx:]

        if not tokens:
            return

        total_est = sum(token_delay_multiplier(t['type']) * self.tempo for t in tokens)
        elapsed_est = 0.0

        for tok in tokens:
            if stop_evt.is_set() or self._closing:
                return
            self._wait_paused(stop_evt)
            if stop_evt.is_set() or self._closing:
                return

            ttype = tok['type']
            base_delay = token_delay_multiplier(ttype) * self.tempo
            if self.humanize_enabled and ttype in ('key', 'fast_key', 'chord'):
                jitter = min(0.012, base_delay * 0.12)
                base_delay = max(0.015, base_delay + random.uniform(-jitter, jitter))

            elapsed_est += base_delay
            step_deadline = time.perf_counter() + base_delay
            hold = min(0.020, max(0.010, base_delay * 0.50))
            roll = (self.roll_ms / 1000.0) if self.roll_ms > 0 else 0.0

            if ttype in ('key', 'fast_key'):
                ch = self.transpose_char(tok['key'])
                self.root.after(
                    0, self._update_visual_step,
                    run_id, tok['start'], tok['end'], (ch,), elapsed_est, total_est,
                )
                self.driver.press_char(ch, hold=hold)
            elif ttype == 'chord':
                chars = [self.transpose_char(k) for k in tok['keys']]
                chord_hold = min(0.028, max(0.012, base_delay * 0.55))
                self.root.after(
                    0, self._update_visual_step,
                    run_id, tok['start'], tok['end'], chars, elapsed_est, total_est,
                )
                self.driver.press_chord(chars, hold=chord_hold, roll=roll)

            self._wait_remaining(step_deadline, stop_evt)

    def _run_midi_pass(self, events: list, cursor_offset: int, run_id: int, stop_evt: threading.Event):
        if cursor_offset > 0:
            start_idx = next((idx for idx, ev in enumerate(events) if ev['start'] >= cursor_offset), 0)
            events = events[start_idx:]

        if not events:
            return

        base_total = sum(ev['delay_before'] for ev in events)
        elapsed_base = 0.0

        for idx, ev in enumerate(events):
            if stop_evt.is_set() or self._closing:
                return
            self._wait_paused(stop_evt)
            if stop_evt.is_set() or self._closing:
                return

            scale = self.tempo / self.midi_base_tempo
            if idx > 0 and ev['delay_before'] > 0:
                gap = ev['delay_before'] * scale
                if self.humanize_enabled:
                    gap = max(0.0, gap + random.uniform(-0.008, 0.008))
                self._wait_remaining(time.perf_counter() + gap, stop_evt)
                elapsed_base += ev['delay_before']

            if stop_evt.is_set() or self._closing:
                return

            chars = [self.transpose_char(k) for k in ev['keys']]
            total_scaled = base_total * scale
            elapsed_scaled = elapsed_base * scale
            self.root.after(
                0, self._update_visual_step,
                run_id, ev['start'], ev['end'], chars, elapsed_scaled, total_scaled,
            )

            roll = (self.roll_ms / 1000.0) if self.roll_ms > 0 else 0.0
            if len(chars) == 1:
                self.driver.press_char(chars[0], hold=0.018)
            else:
                self.driver.press_chord(chars, hold=0.022, roll=roll)


if __name__ == "__main__":
    root = tk.Tk()
    app = PianoAutoplayerGUI(root)
    root.mainloop()
