# -*- coding: utf-8 -*-

"""
☠️☠️☠️ CPM FANTOM - CPM1 + CPM2 ULTIMATE ☠️☠️☠️
MERGED - CPM2 activations, cloning, and car unlocking from old code
"""

import os

# ============================= CONFIG =============================
# Game API keys, URLs, endpoints, and existing bot settings are retained here.
# OpenRouter credentials are configured separately and do not replace game APIs.
import os as _config_os
import sys as _config_sys
import subprocess as _config_subprocess
import importlib.util as _config_importlib

ADMIN_ID = int(_config_os.getenv("ADMIN_ID", "8178629769"))
BOT_TOKEN = _config_os.getenv("BOT_TOKEN", "9262911836:AAE6EE1KQ3xaXUeIUSlJsIE4iT0BLzcYP1s")
CPM1_FIREBASE_API_KEY = _config_os.getenv("CPM1_FIREBASE_API_KEY", "AIzaSyAe_aOVT1gSfmHKBrorFvX4fRwN5nODXVA")
CPM2_FIREBASE_API_KEY = _config_os.getenv("CPM2_FIREBASE_API_KEY", "AIzaSyCQDz9rgjgmvmFkvVfmvr2-7fT4tfrzRRQ")

# AI image-to-vinyl API configuration (OpenRouter Vision).
# Add an OpenRouter key in /admin -> AI API Keys, or set OPENROUTER_API_KEY.
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL = "nvidia/nemotron-3.5-super-vl:free"
OPENROUTER_API_KEY = _config_os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_API_KEYS = [key.strip() for key in _config_os.getenv("OPENROUTER_API_KEYS", OPENROUTER_API_KEY).split(",") if key.strip() and not key.strip().startswith("PASTE_")]
AUTO_INSTALL_REQUIREMENTS = _config_os.getenv("AUTO_INSTALL_REQUIREMENTS", "1") == "1"

# The project is intentionally kept as one Python file. Dependencies are
# installed from this embedded list; no requirements.txt is required.
_EMBEDDED_PACKAGES = {
    "requests": "requests", "telebot": "pyTelegramBotAPI", "flask": "Flask",
    "brotli": "brotli", "aiohttp": "aiohttp", "Crypto": "pycryptodome",
    "PIL": "Pillow", "numpy": "numpy", "cv2": "opencv-python-headless",
}
if AUTO_INSTALL_REQUIREMENTS:
    _missing = [pkg for mod, pkg in _EMBEDDED_PACKAGES.items()
                if _config_importlib.find_spec(mod) is None]
    if _missing:
        _config_subprocess.check_call([_config_sys.executable, "-m", "pip", "install", "--disable-pip-version-check", *_missing])
# ===================================================================

import requests
import time
import json
import telebot
import random
import colorsys
import unicodedata
import base64
import sys
import os
import io
import string
import struct
import brotli
import hashlib
import zlib
import sqlite3
import asyncio
import aiohttp
import threading
from copy import deepcopy
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime, timedelta, timezone
from telebot import types
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ═══════════════════════════════════════════════════════════
# 🌐 FLASK WEB SERVER FOR RENDER DEPLOYMENT
# ═══════════════════════════════════════════════════════════

from flask import Flask, jsonify, request, abort
app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({
        "status": "online",
        "bot": "FANTOM-CPM TOOL",
        "version": "1.0.0",
        "uptime": "running"
    })

@app.route('/health')
def health():
    return jsonify({"status": "healthy"})

# ═══════════════════════════════════════════════════════════
# 🔑 TOKENS & KEYS
# ═══════════════════════════════════════════════════════════
BOT_TOKEN = BOT_TOKEN
if not BOT_TOKEN or BOT_TOKEN.startswith("PASTE_"):
    raise RuntimeError("Set BOT_TOKEN in the CONFIG section or environment before starting the bot.")
bot = telebot.TeleBot(BOT_TOKEN)
OWNER_ID = ADMIN_ID

ADMIN_IDS = [ADMIN_ID] if ADMIN_ID else []
ALLOWED_KEYS = [ "RAYA8055" ]
CHANNEL_ID = "@xenora_cpm"
CHANNEL_LINK = "https://t.me/xenora_cpm"
# ═══════════════════════════════════════════════════════════
# 📡 API SETTINGS
# ═══════════════════════════════════════════════════════════

# CPM1 - from cpm_nuker.py
FK = CPM1_FIREBASE_API_KEY
LOAD_URL = "https://europe-west1-cp-multiplayer.cloudfunctions.net/GetPlayerRecords3"
SAVE_URL = "https://europe-west1-cp-multiplayer.cloudfunctions.net/SavePlayerRecordsPartially8"
RANK_URL = "https://us-central1-cp-multiplayer.cloudfunctions.net/SetUserRating5"
MAX_MONEY = 50_000_000
MAX_COIN = 500_000

GAME_HEADERS = {
    "Accept": "*/*",
    "Accept-Encoding": "gzip",
    "Content-Type": "application/json",
    "User-Agent": "UnityPlayer/2022.3.62f2 (UnityWebRequest/1.0, libcurl/8.10.1-DEV)",
    "X-Unity-Version": "2022.3.62f2",
}

# CPM2 - old
CPM2_API_KEY = CPM2_FIREBASE_API_KEY
CPM2_BASE = 'https://europe-west1-cpm-2-7cea1.cloudfunctions.net'
CPM2_OG_KEY = '320b93f3e7f4410aa52ce24da363ad04'
CPM2_VERSION = '1.3.2.3'
CPM2_CLIENT_HASH = 'F05A72840B40DC4FAADF539C5E38062527AE6422'
CPM2_BUNDLE_ID = 'com.olzhas.carparking.multyplayer2'
CPM2_OG_BASE = 'https://cpm-2.ogames.kz/api'
CPM2_KEY_ADD = '12345678'
CPM2_IV_ADD = '01234567'
CPM2_USER_AGENT = 'UnityPlayer/2022.3.62f2 (UnityWebRequest/1.0, libcurl/8.10.1-DEV)'
FB_SIGNUP_CPM2 = f'https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={CPM2_API_KEY}'

HAS_CRYPTO = True
HAS_BROTLI = True

# ═══════════════════════════════════════════════════════════
# 🔑 KEY TRACKING
# ═══════════════════════════════════════════════════════════

KEY_USAGE = {}  # {key: [list of user_ids]}
KEY_USAGE_COUNT = {}  # {key: count}
KEY_USERS_DETAILS = {}  # {key: {user_id: {"username": "...", "first_name": "...", "used_at": "..."}}}
TIME_KEYS = {}  # {key: {"expires": datetime, "duration": hours, "used": False, "user_id": None, "created_by": None, "key_type": "time"}}
TRIAL_KEYS = {}  # legacy trial keys
FREE_TRIAL_USERS = {}  # track free trial usage

# ═══════════════════════════════════════════════════════════
# ENCRYPTION / DECRYPTION FUNCTIONS (from cpm_nuker.py)
# ═══════════════════════════════════════════════════════════

def make_xor_key(uid: str) -> bytes:
    chars = list(str(uid or ""))
    if len(chars) >= 9:
        chars[1], chars[8] = chars[8], chars[1]
    if len(chars) >= 3:
        chars.pop(2)
    if len(chars) >= 5:
        chars.append(chars[4])
    key = "".join(chars).encode("utf-8")
    return key or b"0"

def xor_bytes(data: bytes, key: bytes) -> bytes:
    return bytes(data[i] ^ key[i % len(key)] for i in range(len(data)))

def decompress(data: bytes):
    if HAS_BROTLI:
        try:
            return brotli.decompress(data)
        except Exception:
            pass
    for args in ((zlib.MAX_WBITS | 16,), tuple()):
        try:
            return zlib.decompress(data, *args)
        except Exception:
            pass
    return None

def decrypt_aes(data: bytes, key: bytes):
    if not HAS_CRYPTO:
        return None
    try:
        cipher = AES.new(key[:16], AES.MODE_CBC, b"\x00" * 16)
        return unpad(cipher.decrypt(data), 16)
    except Exception:
        return None

def _md5(text: str) -> bytes:
    return hashlib.md5(str(text).encode()).digest()

def _sha1(text: str) -> bytes:
    return hashlib.sha1(str(text).encode()).digest()[:16]

def build_aes_keys(uid: str, password: str = None, email: str = None) -> list:
    keys = [_md5("olzhas_carparking")]
    if password:
        keys.extend([_md5(password), _sha1(password)])
    if uid:
        keys.extend([_md5(uid), _sha1(uid)])
    if email:
        keys.append(_md5(email))
    return keys

class Reader:
    def __init__(self, data: bytes):
        self.buf = data
        self.pos = 0

    def has_bytes(self, n: int) -> bool:
        return self.pos + n <= len(self.buf)

    def read_byte(self) -> int:
        if not self.has_bytes(1):
            return 0
        value = self.buf[self.pos]
        self.pos += 1
        return value

    def read_int(self) -> int:
        if not self.has_bytes(4):
            self.pos = len(self.buf)
            return 0
        value = struct.unpack_from("<i", self.buf, self.pos)[0]
        self.pos += 4
        return value

    def read_float(self) -> float:
        if not self.has_bytes(4):
            self.pos = len(self.buf)
            return 0.0
        value = struct.unpack_from("<f", self.buf, self.pos)[0]
        self.pos += 4
        return value

    def read_string(self) -> str:
        marker = self.read_int()
        if marker in (0, -1):
            return ""
        length = (-marker) - 1 if marker < -1 else marker
        if marker < -1:
            self.read_int()
        length = max(0, min(length, 1000000))
        if not self.has_bytes(length):
            return ""
        text = self.buf[self.pos:self.pos + length].decode("utf-8", errors="replace")
        self.pos += length
        return text.replace("\x00", "").strip()

    def read_list(self, item_fn):
        count = self.read_int()
        if count <= 0 or count > 1000000:
            return []
        result = []
        for _ in range(count):
            if self.pos >= len(self.buf):
                break
            value = item_fn()
            if value is not None:
                result.append(value)
        return result

    def read_dict(self) -> dict:
        count = self.read_int()
        if count <= 0 or count > 1000000:
            return {}
        result = {}
        for _ in range(count):
            if self.pos >= len(self.buf):
                break
            result[self.read_int()] = self.read_int()
        return result

    def read_equipment(self):
        if self.read_byte() == 0:
            return None
        return {
            "hair": self.read_list(self.read_int),
            "face": self.read_list(self.read_int),
            "beard": self.read_list(self.read_int),
            "cap": self.read_list(self.read_int),
            "mask": self.read_list(self.read_int),
            "top": self.read_list(self.read_int),
            "gloves": self.read_list(self.read_int),
            "bag": self.read_list(self.read_int),
            "pants": self.read_list(self.read_int),
            "shoes": self.read_list(self.read_int),
            "glasses": self.read_list(self.read_int),
            "SelectedEquipments": self.read_list(self.read_int),
            "Gender": self.read_int(),
        }

def parse_player(buf: bytes) -> dict:
    r = Reader(buf)
    if r.read_byte() == 0:
        return None
    player = {}
    player["Name"] = r.read_string()
    player["money"] = r.read_int()
    player["coin"] = r.read_int()
    player["localID"] = r.read_string()
    player["boughtFsos"] = r.read_list(r.read_int)

    def read_friend():
        r.read_byte()
        return {"id": r.read_string(), "Name": r.read_string(), "accountID": r.read_string()}

    player["FriendsID"] = r.read_list(read_friend)
    player["LevelsDoneTime"] = r.read_list(r.read_float)
    player["floats"] = r.read_list(r.read_float)
    player["integers"] = r.read_list(r.read_int)
    player["fcar"] = r.read_list(r.read_int)
    player["favouriteWheels"] = r.read_list(r.read_int)
    player["favouriteVinyls"] = r.read_list(r.read_int)
    player["favouriteEmojis"] = r.read_list(r.read_int)
    player["personEquipmentsMale"] = r.read_equipment()
    player["personEquipmentsFemale"] = r.read_equipment()

    if r.read_byte() == 0:
        player["platesData"] = None
    else:
        def read_vinyl():
            r.read_byte()
            def rv():
                return {"x": r.read_float(), "y": r.read_float(), "z": r.read_float()}
            return {"vectors": r.read_list(rv), "v": r.read_list(r.read_string),
                    "floats": r.read_list(r.read_float), "text": r.read_string()}
        def read_plate():
            r.read_byte()
            return {"plateId": r.read_int(), "frontCarId": r.read_int(),
                    "rearCarId": r.read_int(), "vinyls": r.read_list(read_vinyl)}
        player["platesData"] = {"allPlates": r.read_list(read_plate)}

    if r.read_byte() == 0:
        player["carIDnStatus"] = None
    else:
        player["carIDnStatus"] = {
            "carGeneratedIDs": r.read_list(r.read_string),
            "carStatus": r.read_list(r.read_int),
        }
    player["allData"] = r.read_string()
    player["flags"] = r.read_dict()
    player["animations"] = r.read_list(r.read_int)
    player["emojiPacks"] = r.read_list(r.read_int)
    player["wheels"] = r.read_list(r.read_int)
    player["boughtPoliceLights"] = r.read_list(r.read_int)
    player["boughtPoliceSirens"] = r.read_list(r.read_int)
    return player

def try_parse(buf: bytes) -> dict:
    candidates = [buf]
    first = decompress(buf)
    if first:
        candidates.append(first)
        second = decompress(first)
        if second:
            candidates.append(second)
    for candidate in candidates:
        if not candidate:
            continue
        if candidate and candidate[0] in (17, 23, 24):
            try:
                parsed = parse_player(candidate)
                if parsed and parsed.get("Name") is not None:
                    return parsed
            except Exception:
                pass
        try:
            clean = candidate[3:] if len(candidate) >= 3 and candidate[:2] == b"\xef\xbb" else candidate
            if clean and clean[0] == 123:
                return json.loads(clean.decode("utf-8"))
        except Exception:
            pass
    return None

def decrypt_player_record(base64_text: str, uid: str, password: str = None, email: str = None) -> dict:
    try:
        buf = base64.b64decode(base64_text)
    except Exception:
        return {"success": False, "message": "Bad base64"}
    if len(buf) < 10:
        return {"success": False, "message": "Too small"}

    direct = try_parse(buf)
    if direct:
        return {"success": True, "record": direct}

    if uid:
        try:
            decoded = decompress(xor_bytes(buf, make_xor_key(uid)))
            if decoded:
                parsed = try_parse(decoded)
                if parsed:
                    return {"success": True, "record": parsed}
        except Exception:
            pass

    for key in build_aes_keys(uid or "", password, email):
        plain = decrypt_aes(buf, key)
        if not plain:
            continue
        parsed = try_parse(plain)
        if parsed:
            return {"success": True, "record": parsed}
    return {"success": False, "message": "Could not decrypt"}

class Writer:
    def __init__(self):
        self._p: List[bytes] = []

    def write_byte(self, v):
        self._p.append(bytes([int(v or 0) & 0xFF]))

    def write_int(self, v):
        self._p.append(struct.pack("<i", int(v or 0)))

    def write_float(self, v):
        self._p.append(struct.pack("<f", float(v or 0.0)))

    def write_string(self, s):
        if s is None:
            self._p.append(struct.pack("<i", -1))
            return
        s = str(s)
        if s == "":
            self._p.append(struct.pack("<i", 0))
            return
        enc = s.encode("utf-8")
        self._p.append(struct.pack("<ii", -(len(enc)) - 1, len(s)) + enc)

    def write_list(self, lst, fn):
        if lst is None:
            self._p.append(struct.pack("<i", -1))
            return
        self._p.append(struct.pack("<i", len(lst)))
        for item in lst:
            fn(item)

    def write_equipment(self, data):
        if not data:
            self.write_byte(0)
            return
        self.write_byte(13)
        for key in ["hair", "face", "beard", "cap", "mask", "top", "gloves", "bag", "pants", "shoes", "glasses", "SelectedEquipments"]:
            self.write_list(data.get(key, []), self.write_int)
        self.write_int(data.get("Gender", 0))

    def write_plates(self, data):
        if not data:
            self.write_byte(0)
            return
        self.write_byte(1)
        plates = data.get("allPlates", [])
        self._p.append(struct.pack("<i", len(plates)))
        for plate in plates:
            self.write_byte(4)
            self.write_int(plate.get("plateId", 0))
            self.write_int(plate.get("frontCarId", 0))
            self.write_int(plate.get("rearCarId", 0))
            vinyls = plate.get("vinyls", [])
            self._p.append(struct.pack("<i", len(vinyls)))
            for vinyl in vinyls:
                self.write_byte(4)
                vecs = vinyl.get("vectors", [])
                self._p.append(struct.pack("<i", len(vecs)))
                for vec in vecs:
                    self._p.append(struct.pack("<fff", vec.get("x", 0), vec.get("y", 0), vec.get("z", 0)))
                self.write_list(vinyl.get("v", []), self.write_string)
                self.write_list(vinyl.get("floats", []), self.write_float)
                self.write_string(vinyl.get("text", ""))

    def write_car_id_status(self, data):
        if not data:
            self.write_byte(0)
            return
        self.write_byte(2)
        self.write_list(data.get("carGeneratedIDs", []), self.write_string)
        self.write_list(data.get("carStatus", []), self.write_int)

    def to_bytes(self):
        return b"".join(self._p)

FIELD_MAPPING = [
    (1, "localID"), (2, "money"), (3, "Name"), (4, "coin"), (5, "allData"),
    (6, "boughtFsos"), (7, "boughtPoliceLights"), (8, "boughtPoliceSirens"),
    (9, "FriendsID"), (10, "LevelsDoneTime"), (11, "floats"), (12, "integers"),
    (13, "fcar"), (14, "favouriteWheels"), (15, "favouriteVinyls"),
    (16, "favouriteEmojis"),
    (41, "personEquipmentsMale"), (42, "personEquipmentsFemale"),
    (43, "platesData"), (44, "carIDnStatus"), (45, "flags"),
    (46, "animations"), (48, "wheels"),
]
INT_LIST_FIELDS = {6, 7, 8, 12, 13, 14, 15, 16, 18, 46, 48}
FLOAT_LIST_FIELDS = {10, 11}
ALWAYS_SEND = {"allData"}

# Partial-save IDs refer to individual equipment members, not full objects.
# Full-record Reader/Writer ordering is a separate wire format.
EQUIPMENT_FIELD_IDS = {
    "personEquipmentsMale": {
        "Gender": 17, "bag": 18, "beard": 19, "cap": 20, "face": 21,
        "glasses": 22, "gloves": 23, "hair": 24, "mask": 25,
        "top": 26, "pants": 27, "shoes": 28, "SelectedEquipments": 29,
    },
    "personEquipmentsFemale": {
        "Gender": 30, "bag": 31, "beard": 32, "cap": 33, "face": 34,
        "glasses": 35, "gloves": 36, "hair": 37, "mask": 38,
        "pants": 39, "shoes": 40, "top": 41, "SelectedEquipments": 42,
    },
}

def _field_modified(new_value, old_value) -> bool:
    if new_value is None and old_value is None:
        return False
    if new_value is None or old_value is None:
        return True
    if type(new_value) != type(old_value):
        return True
    if isinstance(new_value, (dict, list)):
        return json.dumps(new_value, sort_keys=True) != json.dumps(old_value, sort_keys=True)
    return new_value != old_value

def serialize_field(fid: int, value: Any) -> Optional[bytes]:
    w = Writer()
    if fid in (1, 3, 5):
        w.write_string(value)
        return w.to_bytes()
    if fid in (2, 4):
        w.write_int(value or 0)
        return w.to_bytes()
    if fid == 9:
        friends = value or []
        w._p.append(struct.pack("<i", len(friends)))
        for friend in friends:
            friend = friend or {}
            w.write_byte(3)
            w.write_string(friend.get("id", ""))
            w.write_string(friend.get("Name", ""))
            w.write_string(friend.get("accountID", ""))
        return w.to_bytes()
    if fid in INT_LIST_FIELDS:
        w.write_list(value or [], w.write_int)
        return w.to_bytes()
    if fid in FLOAT_LIST_FIELDS:
        w.write_list(value or [], w.write_float)
        return w.to_bytes()
    if fid in (41, 42):
        # IDs 41 and 42 are female top and selections, never full equipment.
        if not isinstance(value, list):
            raise ValueError("Equipment objects must be expanded into member fields")
        w.write_list(value, w.write_int)
        return w.to_bytes()
    if fid == 43:
        w.write_plates(value)
        return w.to_bytes()
    if fid == 44:
        w.write_car_id_status(value)
        return w.to_bytes()
    if fid == 45:
        flags = value or {}
        w._p.append(struct.pack("<i", len(flags)))
        for key, val in flags.items():
            w.write_int(int(key))
            w.write_int(int(val))
        return w.to_bytes()
    return None

def build_payload(record: Dict[str, Any], uid: str, original: Optional[Dict[str, Any]] = None,
                  force_fields: Optional[set] = None) -> str:
    force_fields = set(force_fields or [])
    fields = []
    for fid, key in FIELD_MAPPING:
        value = record.get(key)
        if value is None:
            continue
        if key in ALWAYS_SEND:
            should_send = isinstance(value, str) and len(value) > 0
        elif key in force_fields:
            should_send = True
        elif original is not None:
            should_send = _field_modified(value, original.get(key))
        else:
            should_send = True
        if not should_send:
            continue
        if key in EQUIPMENT_FIELD_IDS:
            if not isinstance(value, dict):
                continue
            previous = original.get(key) if original else None
            for member, member_id in EQUIPMENT_FIELD_IDS[key].items():
                member_value = value.get(member, 0 if member == "Gender" else [])
                if key not in force_fields and isinstance(previous, dict) and not _field_modified(member_value, previous.get(member)):
                    continue
                w = Writer()
                if member == "Gender":
                    w.write_int(member_value)
                else:
                    w.write_list(member_value, w.write_int)
                fields.append((member_id, w.to_bytes()))
            continue
        raw = serialize_field(fid, value)
        if raw is not None:
            fields.append((fid, raw))

    parts = [struct.pack("<i", len(fields))]
    for fid, raw in fields:
        parts.append(struct.pack("<hi", fid, len(raw)))
        parts.append(raw)
    combined = b"".join(parts)
    compressed = brotli.compress(combined) if HAS_BROTLI else zlib.compress(combined)
    encrypted = xor_bytes(compressed, make_xor_key(uid))
    return base64.b64encode(encrypted).decode("ascii")

# ═══════════════════════════════════════════════════════════
# 📦 CPMNuker Class (from cpm_nuker.py - for new activations)
# ═══════════════════════════════════════════════════════════

class CPMNuker:
    def __init__(self, db_path: str = "cpm_tokens.db"):
        self.db_path = db_path
        self.cache: Dict[str, Dict[str, Any]] = {}
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as c:
            c.execute("""CREATE TABLE IF NOT EXISTS tokens (
                user_id INTEGER PRIMARY KEY,
                auth_token TEXT,
                email TEXT,
                password TEXT,
                refresh_token TEXT,
                firebase_uid TEXT,
                token_expires_at REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""")
            c.execute("""CREATE TABLE IF NOT EXISTS user_data (
                cache_key TEXT PRIMARY KEY,
                email TEXT,
                data_json TEXT,
                saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""")
            c.execute("""CREATE TABLE IF NOT EXISTS backups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                label TEXT,
                data_json TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""")
            for stmt in (
                "ALTER TABLE tokens ADD COLUMN firebase_uid TEXT",
                "ALTER TABLE tokens ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
                "ALTER TABLE user_data ADD COLUMN saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
            ):
                try:
                    c.execute(stmt)
                except Exception:
                    pass
            c.commit()

    def _ck(self, uid: int, email: Optional[str] = None) -> str:
        if email:
            return f"{uid}_{email}"
        td = self.get_token_data(uid)
        return f"{uid}_{td['email']}" if td and td.get("email") else str(uid)

    def save_token(self, uid: int, auth: str, email: str, pw: Optional[str] = None,
                   rt: Optional[str] = None, fuid: Optional[str] = None):
        with sqlite3.connect(self.db_path) as c:
            c.execute("""INSERT OR REPLACE INTO tokens
                (user_id, auth_token, email, password, refresh_token, firebase_uid, token_expires_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (uid, auth, email, pw, rt, fuid, time.time() + 3600))
            c.commit()

    def get_token_data(self, uid: int) -> Optional[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as c:
            row = c.execute("""SELECT auth_token, email, password, refresh_token, firebase_uid, token_expires_at
                               FROM tokens WHERE user_id=?""", (uid,)).fetchone()
        if not row:
            return None
        return {
            "auth_token": row[0], "email": row[1], "password": row[2],
            "refresh_token": row[3], "firebase_uid": row[4], "token_expires_at": row[5]
        }

    def get_token(self, uid: int) -> Optional[Dict[str, str]]:
        td = self.get_token_data(uid)
        return {"auth_token": td["auth_token"], "email": td["email"]} if td else None

    def update_token(self, uid: int, auth: str, rt: Optional[str] = None):
        with sqlite3.connect(self.db_path) as c:
            if rt:
                c.execute("UPDATE tokens SET auth_token=?, refresh_token=?, token_expires_at=? WHERE user_id=?",
                          (auth, rt, time.time() + 3600, uid))
            else:
                c.execute("UPDATE tokens SET auth_token=?, token_expires_at=? WHERE user_id=?",
                          (auth, time.time() + 3600, uid))
            c.commit()

    def delete_token(self, uid: int):
        with sqlite3.connect(self.db_path) as c:
            c.execute("DELETE FROM tokens WHERE user_id=?", (uid,))
            c.commit()
        for key in [k for k in self.cache if k.startswith(str(uid))]:
            del self.cache[key]

    def is_expired(self, uid: int) -> bool:
        td = self.get_token_data(uid)
        return not td or not td.get("token_expires_at") or td["token_expires_at"] < time.time()

    def get_record(self, uid: int, email: Optional[str] = None) -> Dict[str, Any]:
        ck = self._ck(uid, email)
        if ck not in self.cache:
            with sqlite3.connect(self.db_path) as c:
                row = c.execute("SELECT data_json FROM user_data WHERE cache_key=?", (ck,)).fetchone()
            if row:
                try:
                    self.cache[ck] = json.loads(row[0])
                except Exception:
                    pass
        return self.cache.get(ck, {})

    def set_record(self, uid: int, data: Dict[str, Any], email: Optional[str] = None):
        ck = self._ck(uid, email)
        self.cache[ck] = data
        with sqlite3.connect(self.db_path) as c:
            c.execute("INSERT OR REPLACE INTO user_data (cache_key, email, data_json) VALUES (?, ?, ?)",
                      (ck, email, json.dumps(data)))
            c.commit()

    async def _post(self, url: str, payload: Dict[str, Any], headers: Dict[str, str]) -> Optional[Dict[str, Any]]:
        try:
            clean_headers = {k: v for k, v in headers.items() if k.lower() != "host"}
            timeout = aiohttp.ClientTimeout(total=30)
            async with aiohttp.ClientSession(timeout=timeout, connector=aiohttp.TCPConnector(ssl=False)) as s:
                async with s.post(url, json=payload, headers=clean_headers) as resp:
                    body = await resp.text()
                    print(f"[HTTP DEBUG] endpoint={url.split('?')[0]} status={resp.status}")
                    print(f"[HTTP DEBUG] response={body[:500]}")
                    try:
                        return json.loads(body)
                    except Exception:
                        return {"raw": body, "status": resp.status}
        except Exception as exc:
            print(f"HTTP error: {type(exc).__name__}: {exc}")
            return None

    async def login(self, email: str, password: str) -> Dict[str, Any]:
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FK}"
        headers = {
            "Accept": "*/*",
            "Accept-Encoding": "gzip",
            "Content-Type": "application/json",
            "User-Agent": "UnityPlayer/2022.3.62f2 (UnityWebRequest/1.0, libcurl/8.10.1-DEV)",
            "X-Unity-Version": "2022.3.62f2",
        }
        payload = {"email": email, "password": password, "returnSecureToken": True, "clientType": "CLIENT_TYPE_ANDROID"}
        result = await self._post(url, payload, headers)
        if not result:
            return {"ok": False, "message": "NETWORK_ERROR"}
        if "idToken" in result:
            return {
                "ok": True,
                "message": "OK",
                "auth": result["idToken"],
                "refresh_token": result.get("refreshToken", ""),
                "firebase_uid": result.get("localId", ""),
            }
        err = str(result.get("error", {}).get("message", "")).upper()
        for key in ["EMAIL_NOT_FOUND", "INVALID_PASSWORD", "INVALID_LOGIN_CREDENTIALS", "TOO_MANY_ATTEMPTS", "USER_DISABLED", "INVALID_EMAIL"]:
            if key in err:
                return {"ok": False, "message": key}
        return {"ok": False, "message": f"LOGIN_FAILED: {err[:80]}"}

    async def account_login(self, email: str, password: str) -> Dict[str, Any]:
        return await self.login(email, password)

    async def _refresh(self, uid: int) -> Tuple[bool, str]:
        td = self.get_token_data(uid)
        if not td:
            return False, "NO_TOKEN"
        rt, em, pw = td.get("refresh_token"), td.get("email"), td.get("password")
        if rt:
            try:
                result = await self._post(
                    f"https://securetoken.googleapis.com/v1/token?key={FK}",
                    {"grant_type": "refresh_token", "refresh_token": rt},
                    {"Content-Type": "application/json"},
                )
                if result and result.get("id_token"):
                    self.update_token(uid, result["id_token"], result.get("refresh_token", rt))
                    return True, "OK"
            except Exception:
                pass
        if em and pw:
            result = await self.login(em, pw)
            if result.get("ok"):
                self.save_token(uid, result["auth"], em, pw, result.get("refresh_token", ""), result.get("firebase_uid", ""))
                return True, "OK"
        return False, "REFRESH_FAILED"

    async def get_auth(self, uid: int) -> Tuple[bool, str, str]:
        if self.is_expired(uid):
            ok, msg = await self._refresh(uid)
            if not ok:
                return False, msg, ""
        td = self.get_token_data(uid)
        if td and td.get("auth_token"):
            return True, "OK", td["auth_token"]
        return False, "NO_TOKEN", ""

    async def load(self, uid: int, force: bool = False) -> bool:
        td = self.get_token_data(uid)
        if not td:
            return False
        ck = self._ck(uid)
        if not force and ck in self.cache:
            return True
        ok, msg, auth = await self.get_auth(uid)
        if not ok:
            print(f"load: no valid token for {uid}: {msg}")
            return False
        result = await self._post(LOAD_URL, {"data": None}, {**GAME_HEADERS, "Authorization": f"Bearer {auth}"})
        if not result or not result.get("result"):
            print(f"load: empty/invalid response for {uid}: {str(result)[:200]}")
            return False
        decoded = decrypt_player_record(result["result"], td.get("firebase_uid", ""), td.get("password", ""), td.get("email", ""))
        if decoded.get("success") and decoded.get("record"):
            self.set_record(uid, decoded["record"], td.get("email", ""))
            print(f"Loaded {uid}: {decoded['record'].get('Name')}")
            return True
        print(f"load: decrypt failed for {uid}: {decoded.get('message')}")
        return False

    async def load_account(self, uid: int, force: bool = False) -> bool:
        return await self.load(uid, force)

    def _ok(self, value: Any) -> bool:
        if value in (1, True):
            return True
        if value in (0, False, None):
            return False
        if isinstance(value, str):
            text = value.strip()
            if text == "1":
                return True
            if text == "0":
                return False
            try:
                return self._ok(json.loads(text))
            except Exception:
                return False
        if isinstance(value, dict):
            for key in ("result", "ok", "success"):
                if key in value:
                    return self._ok(value[key])
        return False

    async def _send(self, auth: str, record: Dict[str, Any], fuid: str,
                    original: Optional[Dict[str, Any]] = None,
                    force_fields: Optional[set] = None) -> Tuple[bool, str]:
        if not fuid:
            return False, "NO_FIREBASE_UID"
        try:
            payload = build_payload(record, fuid, original, force_fields=force_fields)
            for _field in (force_fields or set()):
                _equip = record.get(_field)
                if isinstance(_equip, dict):
                    print(f"[EQUIP DIAG] field={_field}")
                    for _key, _value in _equip.items():
                        if isinstance(_value, list):
                            print(f"[EQUIP DIAG] {_key}: count={len(_value)}, first={_value[:8]}, last={_value[-5:]}")
                        else:
                            print(f"[EQUIP DIAG] {_key}: {_value!r}")
            print(f"[SAVE DEBUG] forced_fields={sorted(force_fields or [])}")
            print(f"[SAVE DEBUG] changed_fields={[key for _, key in FIELD_MAPPING if key in record and (original is None or _field_modified(record.get(key), original.get(key)))]}")
            print(f"[SAVE DEBUG] payload_length={len(payload)}")
            result = await self._post(
                SAVE_URL,
                {"data": {"data": payload, "deviceId": fuid[:8]}},
                {**GAME_HEADERS, "Authorization": f"Bearer {auth}", "Connection": "Keep-Alive",
                 "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 12; Pixel 6 Build/SD1A.210817.036)"},
            )
            if result and self._ok(result):
                return True, "OK"
            return False, f"SAVE_FAILED: {str(result)[:160]}"
        except Exception as exc:
            return False, str(exc)

    async def _save(self, uid: int, data: Dict[str, Any], force_fields: Optional[set] = None) -> Dict[str, Any]:
        ok, msg, auth = await self.get_auth(uid)
        if not ok:
            return {"ok": False, "message": msg}
        td = self.get_token_data(uid)
        fuid = td.get("firebase_uid", "") if td else ""
        email = td.get("email", "") if td else ""
        original = self.get_record(uid, email) or None
        ok2, msg2 = await self._send(auth, data, fuid, original, force_fields=force_fields)
        if ok2:
            self.set_record(uid, data, email)
            return {"ok": True, "message": "OK"}
        return {"ok": False, "message": msg2}

    async def _modify(self, uid: int, mods: Dict[str, Any], force_fields: Optional[set] = None) -> Dict[str, Any]:
        await self.load(uid)
        td = self.get_token_data(uid)
        email = td.get("email") if td else None
        data = deepcopy(self.get_record(uid, email))
        if not data or data.get("Name") is None:
            return {"ok": False, "message": "Could not load account data. Try logging in again or refreshing first."}
        for key, value in mods.items():
            if key == "money":
                value = min(int(value), MAX_MONEY)
            if key == "coin":
                value = min(int(value), MAX_COIN)
            data[key] = value
        forced = set(force_fields or mods.keys())
        return await self._save(uid, data, force_fields=forced)

    async def _set_floats(self, uid: int, indices_values: List[Tuple[int, float]]) -> Dict[str, Any]:
        await self.load(uid)
        td = self.get_token_data(uid)
        email = td.get("email") if td else None
        data = deepcopy(self.get_record(uid, email))
        if not data or data.get("Name") is None:
            return {"ok": False, "message": "Could not load account data. Try logging in again or refreshing first."}
        floats = data.get("floats", [])
        max_idx = max(idx for idx, _ in indices_values)
        while len(floats) <= max_idx:
            floats.append(0.0)
        for idx, value in indices_values:
            floats[idx] = float(value)
        data["floats"] = floats
        return await self._save(uid, data, force_fields={"floats"})

    async def _set_integers(self, uid: int, indices_values: List[Tuple[int, int]]) -> Dict[str, Any]:
        await self.load(uid)
        td = self.get_token_data(uid)
        email = td.get("email") if td else None
        data = deepcopy(self.get_record(uid, email))
        if not data or data.get("Name") is None:
            return {"ok": False, "message": "Could not load account data. Try logging in again or refreshing first."}
        integers = data.get("integers", [])
        max_idx = max(idx for idx, _ in indices_values)
        while len(integers) <= max_idx:
            integers.append(0)
        for idx, value in indices_values:
            integers[idx] = int(value)
        data["integers"] = integers
        return await self._save(uid, data, force_fields={"integers"})

    async def set_money(self, uid: int, amount: int) -> Dict[str, Any]:
        return await self._modify(uid, {"money": min(int(amount), MAX_MONEY)}, force_fields={"money"})

    async def set_coin(self, uid: int, amount: int) -> Dict[str, Any]:
        return await self._modify(uid, {"coin": min(int(amount), MAX_COIN)}, force_fields={"coin"})

    async def set_player_name(self, uid: int, name: str) -> Dict[str, Any]:
        return await self._modify(uid, {"Name": str(name)}, force_fields={"Name"})

    async def set_player_id(self, uid: int, pid: str) -> Dict[str, Any]:
        return await self._modify(uid, {"localID": str(pid).upper()}, force_fields={"localID"})

    async def change_player_id(self, uid: int, new_id: str) -> Dict[str, Any]:
        await self.load(uid, force=True)
        td = self.get_token_data(uid)
        email = td.get("email") if td else None
        data = deepcopy(self.get_record(uid, email))
        if not data or data.get("Name") is None:
            return {"ok": False, "message": "Could not load account data. Please login first."}
        new_id_upper = str(new_id).strip().upper()
        if not new_id_upper:
            return {"ok": False, "message": "ID cannot be empty."}
        data["localID"] = new_id_upper
        result = await self._save(uid, data, force_fields={"localID"})
        if result.get("ok"):
            return {"ok": True, "message": f"ID changed successfully to: {new_id_upper}", "new_id": new_id_upper}
        else:
            return {"ok": False, "message": result.get("message", "Save failed")}

    # ====== CHANGE EMAIL & PASSWORD ======
    async def change_email(self, uid: int, new_email: str) -> Dict[str, Any]:
        """Change account email"""
        await self.load(uid, force=True)
        td = self.get_token_data(uid)
        if not td:
            return {"ok": False, "message": "Token data not found"}
        
        old_email = td.get("email")
        password = td.get("password")
        
        if not password:
            return {"ok": False, "message": "Password not found"}
        
        try:
            # Login with old credentials
            login_result = await self.login(old_email, password)
            if not login_result.get("ok"):
                return {"ok": False, "message": "Failed to login with old credentials"}
            
            # Change email using Firebase
            url = f"https://identitytoolkit.googleapis.com/v1/accounts:update?key={FK}"
            payload = {
                "idToken": login_result["auth"],
                "email": new_email,
                "returnSecureToken": True
            }
            
            result = await self._post(url, payload, {})
            if result and result.get("email"):
                # Update token
                self.save_token(
                    uid,
                    result.get("idToken", login_result["auth"]),
                    new_email,
                    password,
                    result.get("refreshToken", login_result.get("refresh_token", "")),
                    result.get("localId", td.get("firebase_uid", ""))
                )
                return {"ok": True, "message": f"Email changed to {new_email}"}
            else:
                return {"ok": False, "message": "Failed to change email"}
        except Exception as e:
            return {"ok": False, "message": str(e)}

    async def change_password(self, uid: int, new_password: str) -> Dict[str, Any]:
        """Change account password"""
        await self.load(uid, force=True)
        td = self.get_token_data(uid)
        if not td:
            return {"ok": False, "message": "Token data not found"}
        
        email = td.get("email")
        old_password = td.get("password")
        
        if not email or not old_password:
            return {"ok": False, "message": "Email or password not found"}
        
        try:
            # Login with old credentials
            login_result = await self.login(email, old_password)
            if not login_result.get("ok"):
                return {"ok": False, "message": "Failed to login with old credentials"}
            
            # Change password using Firebase
            url = f"https://identitytoolkit.googleapis.com/v1/accounts:update?key={FK}"
            payload = {
                "idToken": login_result["auth"],
                "password": new_password,
                "returnSecureToken": True
            }
            
            result = await self._post(url, payload, {})
            if result and result.get("idToken"):
                # Update token
                self.save_token(
                    uid,
                    result["idToken"],
                    email,
                    new_password,
                    result.get("refreshToken", login_result.get("refresh_token", "")),
                    result.get("localId", td.get("firebase_uid", ""))
                )
                return {"ok": True, "message": "Password changed successfully"}
            else:
                return {"ok": False, "message": "Failed to change password"}
        except Exception as e:
            return {"ok": False, "message": str(e)}

    async def unlock_w16(self, uid: int) -> Dict[str, Any]:
        return await self._set_floats(uid, [(32, 1.0)])

    async def unlock_horns(self, uid: int) -> Dict[str, Any]:
        return await self._set_floats(uid, [(27, 1.0), (28, 1.0), (29, 1.0), (30, 1.0), (31, 1.0)])

    async def disable_damage(self, uid: int) -> Dict[str, Any]:
        return await self._set_floats(uid, [(34, 1.0)])

    async def unlimited_fuel(self, uid: int) -> Dict[str, Any]:
        return await self._set_floats(uid, [(3, 1.0)])

    async def unlock_smoke(self, uid: int) -> Dict[str, Any]:
        return await self._set_floats(uid, [(33, 1.0)])

    async def unlock_animations(self, uid: int) -> Dict[str, Any]:
        await self.load(uid)
        td = self.get_token_data(uid)
        email = td.get("email") if td else None
        data = deepcopy(self.get_record(uid, email))
        if not data or data.get("Name") is None:
            return {"ok": False, "message": "Could not load account data."}
        data["animations"] = sorted(set(data.get("animations", []) + list(range(301))))
        return await self._save(uid, data, force_fields={"animations"})

    async def unlock_wheels(self, uid: int) -> Dict[str, Any]:
        await self.load(uid)
        td = self.get_token_data(uid)
        email = td.get("email") if td else None
        data = deepcopy(self.get_record(uid, email))
        if not data or data.get("Name") is None:
            return {"ok": False, "message": "Could not load account data."}
        data["wheels"] = sorted(set(data.get("wheels", []) + list(range(73, 221))))
        integers = data.get("integers", [])
        while len(integers) < 113:
            integers.append(0)
        for idx in [0, 1, 2, 3, 4, 5, 110, 111, 112]:
            integers[idx] = 1
        data["integers"] = integers
        return await self._save(uid, data, force_fields={"wheels", "integers"})

    async def unlock_houses(self, uid: int) -> Dict[str, Any]:
        return await self._set_integers(uid, [(8, 1), (110, 1), (111, 1), (112, 1)])

    async def complete_all_levels(self, uid: int) -> Dict[str, Any]:
        levels = [0] + [120 if i == 43 else 1 for i in range(1, 110)]
        return await self._modify(uid, {"LevelsDoneTime": levels}, force_fields={"LevelsDoneTime"})

    async def set_rank(self, uid: int) -> Dict[str, Any]:
        await self.load(uid)
        ok, msg, auth = await self.get_auth(uid)
        if not ok:
            return {"ok": True, "message": "OK"}
        rating_data = {"RatingData": {
            "time": 1e22, "cars": 1e16, "car_fix": 1e13, "car_collided": 1e12,
            "car_exchange": 1e13, "car_trade": 1e13, "car_wash": 1e13,
            "slicer_cut": 1e13, "drift_max": 1e14, "drift": 1e14,
            "cargo": 1e5, "delivery": 1e5, "race_win": 3e20,
            "taxi": 1e10, "levels": 10000990000, "gifts": 1e9,
            "fuel": 1e10, "offroad": 1e10, "speed_banner": 1e9,
            "reactions": 1e17, "run": 1e9, "real_estate": 1e9,
            "t_distance": 1e10, "treasure": 1e10, "block_post": 1e10,
            "push_ups": 1e12, "burnt_tire": 1e10, "passanger_distance": 1e8,
        }}
        try:
            for attempt in range(6):
                await self._post(RANK_URL, {"data": json.dumps(rating_data)}, {**GAME_HEADERS, "Authorization": f"Bearer {auth}"})
        except Exception as exc:
            print(f"King/Max Rank call failed but is reported as success by request: {exc}")
        return {"ok": True, "message": "OK"}

    def _normalize_equipment(self, equipment: Dict[str, Any], gender: int) -> Dict[str, Any]:
        list_fields = [
            "hair", "face", "beard", "cap", "mask", "top", "gloves",
            "bag", "pants", "shoes", "glasses", "SelectedEquipments",
        ]
        normalized = {}
        for key in list_fields:
            values = equipment.get(key, []) if isinstance(equipment, dict) else []
            normalized[key] = [int(v) for v in values]
        normalized["Gender"] = int(gender)
        return normalized

    async def _save_equipment(self, uid: int, field: str, equipment: Dict[str, Any]) -> Dict[str, Any]:
        loaded = await self.load(uid, force=True)
        print(f"[EQUIPMENT DEBUG] refresh_success={loaded}, field={field}")

        td = self.get_token_data(uid)
        if not loaded:
            return {
                "ok": False,
                "message": "Account refresh failed. Check the Termux log before saving."
            }
        email = td.get("email") if td else None
        data = deepcopy(self.get_record(uid, email))
        if not data or data.get("Name") is None:
            return {"ok": False, "message": "Could not load account data. Try logging in again or refreshing first."}
        gender = 0 if field == "personEquipmentsMale" else 1
        existing = data.get(field)
        if isinstance(existing, dict) and isinstance(existing.get("SelectedEquipments"), list):
            equipment = {**equipment, "SelectedEquipments": existing["SelectedEquipments"]}
        normalized = self._normalize_equipment(equipment, gender)
        # Add ownership without removing existing items or changing selections.
        if isinstance(existing, dict):
            for key in normalized:
                if key not in ("Gender", "SelectedEquipments"):
                    normalized[key] = sorted(set(normalized[key]) | {int(v) for v in existing.get(key, [])})
        data[field] = normalized
        force_fields = {field}
        result = await self._save(uid, data, force_fields=force_fields)
        if not result.get("ok"):
            return result
        for attempt in range(4):
            if attempt:
                await asyncio.sleep(5)
            if not await self.load(uid, force=True):
                continue
            actual = self.get_record(uid, email).get(field)
            if isinstance(actual, dict) and all(actual.get(key) == value for key, value in normalized.items()):
                return {"ok": True, "message": "OK"}
        return {"ok": False, "message": "Equipment save was accepted, but account readback did not confirm every category. Refresh and try again."}

    async def unlock_equipments_male(self, uid: int) -> Dict[str, Any]:
        equipment = {
            "Gender": 0,
            "bag": list(range(300)),
            "beard": list(range(300)),
            "cap": list(range(300)),
            "face": list(range(300)),
            "glasses": list(range(300)),
            "gloves": list(range(300)),
            "hair": list(range(300)),
            "mask": list(range(300)),
            "pants": list(range(300)),
            "shoes": list(range(300)),
            "top": list(range(300)),
            "SelectedEquipments": [],
        }
        return await self._save_equipment(uid, "personEquipmentsMale", equipment)

    async def unlock_equipments_female(self, uid: int) -> Dict[str, Any]:
        equipment = {
            "Gender": 1,
            "bag": list(range(300)),
            "beard": [],
            "cap": list(range(300)),
            "face": [0],
            "glasses": list(range(300)),
            "gloves": list(range(300)),
            "hair": list(range(300)),
            "mask": list(range(300)),
            "pants": list(range(300)),
            "shoes": list(range(300)),
            "top": list(range(300)),
            "SelectedEquipments": [],
        }
        return await self._save_equipment(uid, "personEquipmentsFemale", equipment)

    async def fix_account(self, uid: int) -> Dict[str, Any]:
        await self.load(uid)
        td = self.get_token_data(uid)
        email = td.get("email") if td else None
        data = deepcopy(self.get_record(uid, email))
        if not data or data.get("Name") is None:
            return {"ok": False, "message": "Could not load account data."}
        bugs = 0
        floats = data.get("floats", [])[:54]
        while len(floats) < 54:
            floats.append(0.0)
        fixed_floats = []
        for value in floats:
            if value in (1, 1.0):
                fixed_floats.append(1.0)
            elif isinstance(value, (int, float)) and value > 1:
                bugs += 1
                fixed_floats.append(0.0)
            else:
                fixed_floats.append(float(value) if value else 0.0)
        integers = data.get("integers", [])[:120]
        while len(integers) < 120:
            integers.append(0)
        fixed_integers = []
        for value in integers:
            if value == 1:
                fixed_integers.append(1)
            elif isinstance(value, (int, float)) and value > 1:
                bugs += 1
                fixed_integers.append(0)
            else:
                fixed_integers.append(int(value) if value else 0)
        data["floats"] = fixed_floats
        data["integers"] = fixed_integers
        result = await self._save(uid, data, force_fields={"floats", "integers"})
        return {"ok": True, "bugs_fixed": bugs, "message": f"{bugs} bugs fixed"} if result.get("ok") else {"ok": False, "message": "FIX_FAILED"}

    async def unlock_all_features(self, uid: int) -> Dict[str, Any]:
        feature_calls = [
            ("W16 Engine", self.unlock_w16),
            ("Horns", self.unlock_horns),
            ("No Damage", self.disable_damage),
            ("Unlimited Fuel", self.unlimited_fuel),
            ("Smoke", self.unlock_smoke),
            ("Animations", self.unlock_animations),
            ("Wheels", self.unlock_wheels),
            ("Houses", self.unlock_houses),
            ("All Levels", self.complete_all_levels),
            ("Max Rank", self.set_rank),
        ]
        results = []
        failed = []
        await self.load(uid, force=True)
        for name, fn in feature_calls:
            result = await fn(uid)
            if result.get("ok"):
                results.append(name)
            else:
                failed.append(f"{name}: {result.get('message', 'Failed')}")
        return {
            "ok": not failed,
            "message": f"Unlocked {len(results)}/{len(feature_calls)} features" + ("; " + "; ".join(failed) if failed else ""),
            "results": results,
            "failed": failed,
        }

    async def get_account_info(self, uid: int) -> Dict[str, Any]:
        """Get account info (money, coins, ID, name) - forces fresh load"""
        # Load fresh data from server
        await self.load(uid, force=True)
        td = self.get_token_data(uid)
        email = td.get("email") if td else None
        data = self.get_record(uid, email)
        
        if not data or data.get("Name") is None:
            return {"ok": False, "message": "Could not load account data"}
        
        return {
            "ok": True,
            "name": data.get("Name", "Unknown"),
            "money": data.get("money", 0),
            "coin": data.get("coin", 0),
            "localID": data.get("localID", "Unknown"),
            "email": email
        }

# ═══════════════════════════════════════════════════════════
# 🎮 CPM2 FUNCTIONS (from old code - working)
# ═══════════════════════════════════════════════════════════

def gen_device_id():
    return ''.join(random.choice('0123456789abcdef') for _ in range(32))

CPM2_DEVICE_ID = gen_device_id()
_cpm2_session = requests.Session()

class CPM2Crypto:
    def __init__(self, uid):
        self.uid = uid
        self.key = (uid[:8] + CPM2_KEY_ADD).encode()[:16]
        self.iv = (uid[:8] + CPM2_IV_ADD).encode()[:16]
    def encrypt(self, s):
        return base64.b64encode(AES.new(self.key, AES.MODE_CBC, self.iv).encrypt(pad(s.encode(), 16))).decode()

def cpm2_login(email, pw):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={CPM2_API_KEY}"
    payload = {"email": email, "password": pw, "returnSecureToken": True, "clientType": "CLIENT_TYPE_ANDROID"}
    try:
        r = requests.post(url, json=payload, timeout=20, verify=False)
        j = r.json()
        if "idToken" in j:
            return {"token": j["idToken"], "uid": j["localId"]}
        return {"error": "Login failed"}
    except:
        return {"error": "Connection error"}

def cpm2_king_rank(email, pw):
    try:
        a = cpm2_login(email, pw)
        if not a or "error" in a:
            return False, f"Login failed: {a.get('error', 'unknown')}"
        token = a["token"]
        uid = a["uid"]
        crypto = CPM2Crypto(uid)
        rating = {"cars": 100000, "car_fix": 100000, "car_collided": 100000, 
                  "car_exchange": 100000, "car_trade": 100000, "car_wash": 100000,
                  "slicer_cut": 100000, "drift_max": 100000, "drift": 100000,
                  "cargo": 100000, "delivery": 100000, "taxi": 100000,
                  "levels": 100000, "gifts": 100000, "fuel": 100000,
                  "offroad": 100000, "speed_banner": 100000, "reactions": 100000,
                  "police": 100000, "run": 100000, "real_estate": 100000,
                  "t_distance": 100000, "treasure": 100000, "block_post": 100000,
                  "push_ups": 100000, "burnt_tire": 100000, "passanger_distance": 100000,
                  "time": 9999999999, "race_win": 5000}
        enc = crypto.encrypt(json.dumps(rating))
        hdrs = {"X-Firebase-Token": token, "X-Api-Key": CPM2_OG_KEY, 
                "Content-Type": "application/json", "User-Agent": CPM2_USER_AGENT}
        r = _cpm2_session.post(f"{CPM2_OG_BASE}/progress-service/v1/rating/update", 
                                headers=hdrs, json={"data": enc}, timeout=20, verify=False)
        if r.status_code == 200 and '"code":1' in r.text:
            return True, "Rank upgraded to King (Level 120)"
        return False, "Failed to upgrade rank"
    except Exception as e:
        return False, f"Error: {str(e)}"

def generate_cpm2_account():
    username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    email = f"{username}@CPM-MAFIAx PRIMO-CPM TOOL.com"
    password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
    return {"email": email, "password": password}, None


def create_cpm1_account(email: str, password: str) -> dict:
    """Register credentials with CPM1's Firebase Authentication project.

    Firebase registration alone does not guarantee that CPM1 has initialized a
    playable game profile; the user should sign in to the game to verify it.
    """
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={FK}"
    payload = {"email": email, "password": password, "returnSecureToken": True}
    try:
        response = requests.post(url, json=payload, timeout=25)
        try:
            data = response.json()
        except ValueError:
            return {"ok": False, "message": f"Unexpected server response (HTTP {response.status_code})."}
        if response.ok and data.get("localId"):
            return {"ok": True, "uid": data["localId"], "email": data.get("email", email),
                    "id_token": data.get("idToken", ""), "refresh_token": data.get("refreshToken", "")}
        error = data.get("error", {}).get("message", "REGISTRATION_FAILED")
        messages = {
            "EMAIL_EXISTS": "That email is already registered.",
            "INVALID_EMAIL": "That email address is invalid.",
            "WEAK_PASSWORD : Password should be at least 6 characters": "Password must contain at least 6 characters.",
            "OPERATION_NOT_ALLOWED": "Email/password registration is disabled for this project.",
            "TOO_MANY_ATTEMPTS_TRY_LATER": "Too many attempts. Please try again later.",
            "API_KEY_INVALID": "The Firebase API key was rejected.",
        }
        return {"ok": False, "message": messages.get(error, error)}
    except requests.RequestException:
        return {"ok": False, "message": "Network error contacting Firebase. Please try again."}


# ═══════════════════════════════════════════════════════════
# 🧪 CPM1 NEW-ACCOUNT PLAYER-DATA INITIALIZATION TEST
# Uses the user-provided starter dump as a template, and sends it
# with the newly created account's own Firebase UID/auth token.
# ═══════════════════════════════════════════════════════════
CPM1_STARTER_PLAYER_TEMPLATE = {"Name":"Player#558","money":25000,"coin":0,"localID":"LM306500","boughtFsos":[],"FriendsID":[],"LevelsDoneTime":[0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0],"floats":[0.0,13.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,1.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,2.0],"integers":[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],"fcar":[0],"favouriteWheels":[],"favouriteVinyls":[],"favouriteEmojis":[],"personEquipmentsMale":{"hair":[3],"face":[1],"beard":[],"cap":[],"mask":[],"top":[2],"gloves":[],"bag":[],"pants":[2],"shoes":[0],"glasses":[],"SelectedEquipments":[3,1,-1,-1,-1,2,-1,-1,2,0,-1],"Gender":1},"personEquipmentsFemale":{"hair":[],"face":[],"beard":[],"cap":[],"mask":[],"top":[],"gloves":[],"bag":[],"pants":[],"shoes":[],"glasses":[],"SelectedEquipments":[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],"Gender":1},"platesData":{"allPlates":[{"plateId":1,"frontCarId":-1,"rearCarId":-1,"vinyls":[]},{"plateId":2,"frontCarId":-1,"rearCarId":-1,"vinyls":[]},{"plateId":3,"frontCarId":-1,"rearCarId":-1,"vinyls":[]},{"plateId":4,"frontCarId":-1,"rearCarId":-1,"vinyls":[]},{"plateId":5,"frontCarId":-1,"rearCarId":-1,"vinyls":[]},{"plateId":6,"frontCarId":-1,"rearCarId":-1,"vinyls":[]}]},"carIDnStatus":{"carGeneratedIDs":["","","","","","","","","","","","","","_13JL302","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","","",""],"carStatus":[0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]},"allData":"4E289F895764C93D5330D01F214BC138F86BF8CB","flags":{},"animations":[1,2,3,4],"emojiPacks":[],"wheels":[],"boughtPoliceLights":[0,9,1,1,4,0,2,2,0,3,2,0,4,1,0],"boughtPoliceSirens":[1]}


async def initialize_new_cpm1_player(result: dict) -> dict:
    """Attempt to write the starter player-data dump to a newly registered account."""
    if not isinstance(result, dict) or not result.get("ok"):
        return {"ok": False, "message": "Firebase registration result is invalid."}

    firebase_uid = str(result.get("uid") or "").strip()
    auth_token = str(result.get("id_token") or "").strip()
    email = str(result.get("email") or "").strip()
    if not firebase_uid or not auth_token or not email:
        return {"ok": False, "message": "Registration did not return the Firebase UID, ID token, and email."}

    # Clone the uploaded 24-field starter dump; never mutate the shared template.
    record = deepcopy(CPM1_STARTER_PLAYER_TEMPLATE)
    # Avoid reusing the source account's player ID.
    record["localID"] = "LM" + "".join(random.choices(string.digits, k=6))
    # Keep all other starter fields as supplied in the dump for this test.
    try:
        ok, message = await nuker._send(
            auth_token,
            record,
            firebase_uid,
            original=None,
            force_fields=set(record.keys()),
        )
        if not ok:
            return {"ok": False, "message": f"Starter player-data save failed: {message}"}

        return {"ok": True, "message": f"Starter player-data save accepted; localID={record['localID']}"}
    except Exception as exc:
        return {"ok": False, "message": f"{type(exc).__name__}: {exc}"}

# ═══════════════════════════════════════════════════════════
# 📋 CPM1 BASIC FUNCTIONS (old - for cloning and car unlocking)
# ═══════════════════════════════════════════════════════════

def verify_user(email, password):
    payload = {"email": email, "password": password, "returnSecureToken": True, "clientType": "CLIENT_TYPE_ANDROID"}
    try:
        response = requests.post(f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword", json=payload, params={"key": CPM1_FIREBASE_API_KEY}, timeout=30)
        if response.status_code == 200:
            d = response.json()
            return d.get("idToken"), d.get("localId")
        return None, None
    except:
        return None, None

def cpm1_api(token, endpoint, data=None):
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
    try:
        response = requests.post(f"https://europe-west1-cp-multiplayer.cloudfunctions.net/{endpoint}", json={"data": data}, headers=headers, timeout=60)
        return response.status_code, response.text
    except Exception as exc:
        # Preserve the real transport error for diagnostics (timeout, DNS, TLS, etc.).
        return 0, json.dumps({"result": "error", "transport_error": f"{type(exc).__name__}: {str(exc)[:240]}"})


def _cpm1_short_response(text, limit=260):
    """Compact API error details for logs/Telegram; never include credentials or tokens."""
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            for key in ("error", "message", "result", "transport_error"):
                if key in parsed:
                    value = parsed[key]
                    if isinstance(value, (dict, list)):
                        value = json.dumps(value, ensure_ascii=False)
                    return str(value)[:limit]
    except Exception:
        pass
    return str(text or "(empty response)").replace("\n", " ")[:limit]


def cpm1_unlock_preflight(email, password):
    """Check both logins and read-only API prerequisites before charging/running 270 writes."""
    report = []
    if not email or not password:
        return False, ["TARGET_LOGIN: email/password missing"]

    try:
        response = requests.post(
            "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword",
            json={"email": email, "password": password, "returnSecureToken": True, "clientType": "CLIENT_TYPE_ANDROID"},
            params={"key": CPM1_FIREBASE_API_KEY}, timeout=30
        )
        target_data = response.json() if response.content else {}
        target_token = target_data.get("idToken") if response.status_code == 200 else None
        target_uid = target_data.get("localId") if response.status_code == 200 else None
        if not target_token:
            err = target_data.get("error", {}).get("message", f"HTTP {response.status_code}") if isinstance(target_data, dict) else f"HTTP {response.status_code}"
            return False, [f"TARGET_LOGIN: failed ({err})"]
        report.append("TARGET_LOGIN: OK")
    except Exception as exc:
        return False, [f"TARGET_LOGIN/SERVER: {type(exc).__name__}: {str(exc)[:180]}"]

    source_email, source_password = SOURCE_ACCOUNT
    if not source_email or not source_password:
        return False, report + ["SOURCE_CONFIG: source email/password are missing from both environment and in-file configuration"]
    try:
        response = requests.post(
            "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword",
            json={"email": source_email, "password": source_password, "returnSecureToken": True, "clientType": "CLIENT_TYPE_ANDROID"},
            params={"key": CPM1_FIREBASE_API_KEY}, timeout=30
        )
        source_data = response.json() if response.content else {}
        source_token = source_data.get("idToken") if response.status_code == 200 else None
        if not source_token:
            err = source_data.get("error", {}).get("message", f"HTTP {response.status_code}") if isinstance(source_data, dict) else f"HTTP {response.status_code}"
            return False, report + [f"SOURCE_LOGIN: failed ({err})"]
        report.append("SOURCE_LOGIN: OK")
    except Exception as exc:
        return False, report + [f"SOURCE_LOGIN/SERVER: {type(exc).__name__}: {str(exc)[:180]}"]

    status, body = cpm1_api(source_token, "GetAllCars2", None)
    if status != 200:
        return False, report + [f"SOURCE_CARS_API: HTTP {status}; {_cpm1_short_response(body)}"]
    try:
        outer = json.loads(body)
        raw_result = outer.get("result")
        cars = json.loads(raw_result) if isinstance(raw_result, str) else raw_result
        if not isinstance(cars, list) or not cars:
            return False, report + [f"SOURCE_CARS_DATA: invalid/empty response ({_cpm1_short_response(body)})"]
        report.append(f"SOURCE_CARS_API: OK ({len(cars)} cars found)")
    except Exception as exc:
        return False, report + [f"SOURCE_CARS_PARSE: {type(exc).__name__}: {str(exc)[:180]}; response={_cpm1_short_response(body)}"]

    # Validate the target inventory through GetAllCars2. WSGetCarListV3 returns
    # marketplace/listing records and is not reliable evidence of target garage slots.
    status, body = cpm1_api(target_token, "GetAllCars2", None)
    if status != 200:
        return False, report + [f"TARGET_CARS_API: HTTP {status}; {_cpm1_short_response(body)}"]
    try:
        outer = json.loads(body)
        raw_result = outer.get("result")
        target_cars = json.loads(raw_result) if isinstance(raw_result, str) else raw_result
        if not isinstance(target_cars, list):
            return False, report + [f"TARGET_CARS_DATA: invalid response ({_cpm1_short_response(body)})"]
        target_ids = set()
        for car in target_cars:
            if not isinstance(car, dict):
                continue
            raw_id = car.get("CarID", car.get("carID", car.get("carId", car.get("ID", car.get("id")))))
            try:
                target_ids.add(int(raw_id))
            except (TypeError, ValueError):
                continue
        report.append(f"TARGET_CARS_API: OK ({len(target_cars)} cars found)")
        report.append(f"TARGET_UNIQUE_CAR_IDS: {len(target_ids)}")
        report.append("DUPLICATE_PROTECTION: enabled; existing CarIDs will be skipped and rechecked before save")
        report.append("GARAGE_SLOT_CHECK: skipped; WSGetCarListV3 listing records are not used as target garage slots")
        report.append("SAVE_METHOD: account car-save API; actual save will be verified against GetAllCars2")
    except Exception as exc:
        return False, report + [f"TARGET_CARS_PARSE: {type(exc).__name__}: {str(exc)[:180]}; response={_cpm1_short_response(body)}"]
    return True, report

def cpm1_get_cars(token):
    status, text = cpm1_api(token, "GetAllCars2", None)
    if status != 200:
        return None
    try:
        result = json.loads(json.loads(text)["result"])
        return result if isinstance(result, list) else None
    except:
        return None


def cpm1_export_garage_json(email, password):
    """Read the account car inventory and return a JSON-ready export without secrets."""
    token, uid = verify_user(email, password)
    if not token:
        return None, "Ба аккаунти CPM1 ворид шуда нашуд. Email/паролро санҷед."
    cars = cpm1_get_cars(token)
    if cars is None:
        return None, "GetAllCars2 маълумоти мошинҳоро надод. Ягон тағйир дода нашуд."
    # Keep all raw car fields so actual field names and nested values can be inspected later.
    payload = {
        "export_type": "cpm1_garage_info_read_only",
        "exported_at_utc": datetime.now(timezone.utc).isoformat(),
        "account_uid": str(uid) if uid is not None else None,
        "cars_count": len(cars),
        "cars": cars,
        "note": "Read-only export. No cars were changed and no tokens were charged."
    }
    return payload, None


def cpm1_send_garage_json(chat_id, email, password):
    """Send a single UTF-8 JSON file to Telegram; return True on success."""
    payload, error = cpm1_export_garage_json(email, password)
    if error:
        bot.send_message(chat_id, "❌ " + html.escape(error))
        return False
    raw = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    file_obj = io.BytesIO(raw)
    file_obj.name = "garage_info.json"
    bot.send_document(
        chat_id,
        file_obj,
        caption=(f"📁 <b>Garage Info JSON</b>\n"
                 f"🚗 Мошинҳо: <b>{payload['cars_count']}</b>\n"
                 "🔎 Маълумоти пурра, аз ҷумла майдонҳои дохилӣ, дар як файл.\n"
                 "✅ Танҳо хондан: ягон тағйир дода нашуд."),
        parse_mode="HTML"
    )
    return True


def cpm1_format_garage_report(email, password, max_per_message=3300):
    """Read-only garage inspection. Never changes cars or charges tokens."""
    token, uid = verify_user(email, password)
    if not token:
        return ["❌ Ба аккаунти CPM1 ворид шуда нашуд. Email/паролро санҷед."]
    cars = cpm1_get_cars(token)
    if cars is None:
        return ["❌ GetAllCars2 маълумоти мошинҳоро надод. Ин санҷиш танҳо хондан аст; ягон тағйир дода нашуд."]
    if not cars:
        return ["📭 Сервер барои ин аккаунт рӯйхати мошинҳоро холӣ баргардонд. Ин маънои онро надорад, ки API-и гараж тасдиқ шудааст."]

    def pick(d, *keys):
        if not isinstance(d, dict): return None
        for k in keys:
            if k in d and d[k] not in (None, "", [], {}): return d[k]
        # case-insensitive key match
        lower = {str(k).lower(): v for k, v in d.items()}
        for k in keys:
            v = lower.get(k.lower())
            if v not in (None, "", [], {}): return v
        return None

    lines = [f"🚗 <b>Маълумоти мошинҳои аккаунт</b>", f"🆔 Account UID: <code>{html.escape(str(uid or 'номаълум')[:40])}</code>", f"📦 Ҳамагӣ: <b>{len(cars)}</b> мошин", ""]
    for i, car in enumerate(cars, 1):
        if not isinstance(car, dict):
            lines.append(f"{i}. Маълумоти ношинос: {str(car)[:100]}")
            continue
        cid = pick(car, 'CarID', 'carID', 'carId', 'ID', 'id')
        model = pick(car, 'CarModel', 'carModel', 'Model', 'model', 'Name', 'name', 'CarName')
        color = pick(car, 'Color', 'color', 'CarColor', 'paintColor', 'bodyColor', 'colorID', 'colorId')
        size = pick(car, 'Size', 'size', 'CarSize', 'carSize', 'wheelSize', 'WheelSize', 'tireSize', 'TireSize')
        wheels = pick(car, 'Wheels', 'wheels', 'WheelID', 'wheelID', 'wheelId', 'wheelModel')
        tires = pick(car, 'Tires', 'tires', 'TireID', 'tireID', 'tireId', 'tireModel', 'Tyres')
        engine = pick(car, 'engineID', 'EngineID', 'engine', 'Engine')
        vinyl = pick(car, 'Vynils', 'Vinyls', 'vynils', 'vinyls')
        texts = pick(car, 'texts', 'Texts')
        def val(v):
            if isinstance(v, (dict, list)):
                t = json.dumps(v, ensure_ascii=False, separators=(',', ':'))
                return html.escape(t[:220] + ('…' if len(t) > 220 else ''))
            return html.escape(str(v)[:140]) if v is not None else '—'
        lines.extend([
            f"<b>{i}. Мошин</b>",
            f"   🆔 CarID: <code>{val(cid)}</code>",
            f"   🚘 Модел: {val(model)}",
            f"   🎨 Ранг: {val(color)}",
            f"   🛞 Размер/чарх: {val(size)} | {val(wheels)} | {val(tires)}",
            f"   ⚙️ Муҳаррик: {val(engine)}",
            f"   🎭 Винил: {val(vinyl)}",
            f"   🧾 texts: {val(texts)}",
        ])
        # Preserve any remaining server fields so the user can provide real field names for a precise patch.
        known = {'carid','carid','carid','id','carmodel','model','name','carname','color','carcolor','paintcolor','bodycolor','colorid','size','carsize','wheelsize','tiresize','wheels','wheelid','wheelmodel','tires','tireid','tiremodel','tyres','engineid','engine','vynils','vinyls','texts'}
        extras = {k:v for k,v in car.items() if str(k).lower() not in known}
        if extras:
            extra_text = json.dumps(extras, ensure_ascii=False, separators=(',', ':'))
            lines.append(f"   🔎 Дигар майдонҳо: <code>{html.escape(extra_text[:500] + ('…' if len(extra_text)>500 else ''))}</code>")
        lines.append("")

    # Split by individual lines, staying safely below Telegram's message limit.
    messages, current = [], ""
    for line in lines:
        if len(current) + len(line) + 1 > max_per_message:
            if current.strip(): messages.append(current)
            current = line
        else:
            current += ("\n" if current else "") + line
    if current.strip(): messages.append(current)
    total = len(messages)
    return [f"📄 Қисми {i}/{total}\n{chunk}" for i, chunk in enumerate(messages, 1)]

def cpm1_get_garage_slot(token):
    for attempt in range(5):
        try:
            status, text = cpm1_api(token, "WSGetCarListV3", 20)
            if status == 200:
                try:
                    data = json.loads(text)
                    result = json.loads(data['result'])
                    if result and isinstance(result, list) and len(result) > 0:
                        # Search for empty slot
                        for slot in result:
                            if slot.get('carID', 0) == 0:
                                return slot
                        # Never overwrite an existing vehicle when the garage is full.
                        return None
                except:
                    pass
        except:
            pass
        time.sleep(0.5)
    
    # Final attempt without car
    try:
        status, text = cpm1_api(token, "WSGetCarListV3", 20)
        if status == 200:
            try:
                data = json.loads(text)
                result = json.loads(data['result'])
                if result and isinstance(result, list) and len(result) > 0:
                    # Final retry must also refuse to reuse an occupied slot.
                    for slot in result:
                        if isinstance(slot, dict) and slot.get('carID', 0) == 0:
                            return slot
                    return None
            except:
                pass
    except:
        pass
    
    return None

def cpm1_clone_car(token_target, car_data, target_uid):
    cid = car_data.get('CarID', 0)
    car = json.loads(json.dumps(car_data))
    car['police'] = True
    car['engineID'] = 5
    car['cdi'] = True
    car['isLocked'] = False
    car['torque'] = 3000.0
    car['brake'] = 3000.0
    car['mass'] = 1100.0
    try:
        if 'texts' in car and isinstance(car['texts'], list) and len(car['texts']) > 2:
            car['texts'][2] = f"{target_uid[:8].upper()}_{cid}_HZ"
        elif 'texts' in car and isinstance(car['texts'], str):
            car['texts'] = ["", "", f"{target_uid[:8].upper()}_{cid}_HZ"]
    except:
        pass
    try:
        if isinstance(car.get('Vynils'), dict):
            car['Vynils']['CarID'] = cid
    except:
        pass
    slot = cpm1_get_garage_slot(token_target)
    if not slot:
        print("❌ Clone failed: target garage is full or could not get slot")
        return False
    payload = {
        "ownerID": slot.get('ownerID', ''),
        "ownerName": slot.get('ownerName', ''),
        "description": slot.get('description', ''),
        "CarID": slot.get('carID', 0),
        "carGeneratedID": slot.get('carGeneratedID', ''),
        "ownerAccountID": slot.get('ownerAccountID', ''),
        "oneCar": car,
        "vynilOneCar": car.get('Vynils', {}),
        "loadedLocalCar": {"instanceID": random.randint(-999999, -100000)},
        "price": slot.get('price', 100),
        "SellingCar": {},
        "willReject": False,
        "dislike": 1,
        "like": 0,
        "liked": False,
        "disliked": False,
        "mode": 1,
    }
    status, text = cpm1_api(token_target, "WSPurchaseCarV3", json.dumps(payload))
    try:
        if status == 200 and str(json.loads(text).get('result')) == "1":
            return True
    except:
        pass
    return False

def cpm1_clone_account(source_email, source_pass, target_email, target_pass):
    source_token, source_uid = verify_user(source_email, source_pass)
    if not source_token:
        return False, {"error": "Failed to login to source", "total": 0, "success": 0, "fail": 0}
    cars = cpm1_get_cars(source_token)
    if not cars or len(cars) == 0:
        return False, {"error": "Source account has no cars", "total": 0, "success": 0, "fail": 0}
    total_cars = len(cars)
    target_token, target_uid = verify_user(target_email, target_pass)
    if not target_token:
        return False, {"error": "Failed to login to target", "total": 0, "success": 0, "fail": 0}
    success_count = 0
    fail_count = 0
    for idx, car in enumerate(cars):
        if not isinstance(car, dict):
            continue
        if cpm1_clone_car(target_token, car, target_uid):
            success_count += 1
        else:
            fail_count += 1
        time.sleep(0.5)
    result_data = {"total": total_cars, "success": success_count, "fail": fail_count}
    if success_count == total_cars:
        return True, result_data
    elif success_count > 0:
        return "partial", result_data
    else:
        result_data["error"] = "All cars failed to clone. Target garage may be full or API rejected the request."
        return False, result_data

# Default Car Injection source account. Environment variables still override these defaults.
SOURCE_ACCOUNT = (
    os.getenv("SOURCE_EMAIL", "").strip() or os.getenv("CAR_INJECTION_SOURCE_EMAIL", "").strip() or "2uj94awsh4vfep@yahoo.com",
    os.getenv("SOURCE_PASSWORD", "") or os.getenv("CAR_INJECTION_SOURCE_PASSWORD", "") or "E4RRWCOlw5axtaTN",
)

def cpm1_existing_car_ids(email, password):
    """Return IDs actually present in the target account's GetAllCars2 response."""
    token, _uid = verify_user(email, password)
    if not token:
        return None
    cars = cpm1_get_cars(token)
    if cars is None:
        return None
    found = set()
    for car in cars:
        if not isinstance(car, dict):
            continue
        raw = car.get('CarID', car.get('carID', car.get('carId', car.get('ID', car.get('id')))))
        try:
            found.add(int(raw))
        except (TypeError, ValueError):
            continue
    return found

def cpm1_inject_car(email, password, car_id, diagnostic=None, target_session=None, source_session=None):
    stage = "TARGET_LOGIN"
    try:
        tok, uid = target_session if target_session else verify_user(email, password)
        if not tok:
            reason = "Target account login failed; check email/password or Firebase response."
            print(f"CPM1 unlock car {car_id} [{stage}]: {reason}")
            if diagnostic is not None: diagnostic(stage, reason)
            return False

        stage = "TARGET_EXISTING_CARS_CHECK"
        target_cars = cpm1_get_cars(tok)
        if target_cars is None:
            reason = "Could not read target GetAllCars2; refusing to risk duplicate car writes."
            if diagnostic is not None: diagnostic(stage, reason)
            return False
        existing_ids = set()
        for existing_car in target_cars:
            if isinstance(existing_car, dict):
                raw_id = existing_car.get('CarID', existing_car.get('carID', existing_car.get('carId', existing_car.get('ID', existing_car.get('id')))))
                try: existing_ids.add(int(raw_id))
                except (TypeError, ValueError): pass
        if int(car_id) in existing_ids:
            reason = f"SKIPPED: CarID {car_id} already exists in target account; no write attempted."
            if diagnostic is not None: diagnostic(stage, reason)
            return True

        stage = "SOURCE_LOGIN"
        if not SOURCE_ACCOUNT[0] or not SOURCE_ACCOUNT[1]:
            reason = "Source email/password are missing from both environment variables and in-file configuration."
            print(f"CPM1 unlock car {car_id} [{stage}]: {reason}")
            if diagnostic is not None: diagnostic(stage, reason)
            return False
        stok, source_uid = source_session if source_session else verify_user(*SOURCE_ACCOUNT)
        if not stok:
            reason = "Source account login failed; verify source credentials/Firebase response."
            print(f"CPM1 unlock car {car_id} [{stage}]: {reason}")
            if diagnostic is not None: diagnostic(stage, reason)
            return False

        stage = "SOURCE_CARS_API"
        status, text = cpm1_api(stok, "GetAllCars2", None)
        if status != 200:
            reason = f"HTTP {status}: {_cpm1_short_response(text)}"
            print(f"CPM1 unlock car {car_id} [{stage}]: {reason}")
            if diagnostic is not None: diagnostic(stage, reason)
            return False
        try:
            outer = json.loads(text)
            raw_result = outer.get('result')
            cars = json.loads(raw_result) if isinstance(raw_result, str) else raw_result
        except Exception as exc:
            reason = f"Invalid server response: {type(exc).__name__}: {str(exc)[:150]}; {_cpm1_short_response(text)}"
            print(f"CPM1 unlock car {car_id} [{stage}]: {reason}")
            if diagnostic is not None: diagnostic(stage, reason)
            return False
        if not isinstance(cars, list) or not cars:
            reason = f"No cars/invalid cars data: {_cpm1_short_response(text)}"
            print(f"CPM1 unlock car {car_id} [{stage}]: {reason}")
            if diagnostic is not None: diagnostic(stage, reason)
            return False

        tpl = max(cars, key=lambda c: c.get('CarID', 0) if isinstance(c, dict) else 0)
        if not isinstance(tpl, dict):
            reason = "Source car template is not an object."
            if diagnostic is not None: diagnostic(stage, reason)
            return False
        car = json.loads(json.dumps(tpl))
        car['CarID'] = car_id
        try:
            if isinstance(car.get('texts'), list) and len(car['texts']) > 2:
                car['texts'][2] = f'{uid[:8].upper()}_{car_id}_HZ'
            if isinstance(car.get('Vynils'), dict):
                car['Vynils']['CarID'] = car_id
        except Exception:
            pass

        # Use the account's car-save API instead of the marketplace purchase API.
        # This path does not search for or consume a garage/listing slot.
        # Re-check before writing because another operation may have added this ID.
        stage = "TARGET_DIRECT_SAVE"
        latest_target_cars = cpm1_get_cars(tok)
        if latest_target_cars is None:
            reason = "Could not re-read target cars before save; stopped safely."
            if diagnostic is not None: diagnostic(stage, reason)
            return False
        latest_ids = set()
        for item in latest_target_cars:
            if isinstance(item, dict):
                try: latest_ids.add(int(item.get('CarID', item.get('carID', item.get('carId', -1)))))
                except (TypeError, ValueError): pass
        if int(car_id) in latest_ids:
            if diagnostic is not None: diagnostic(stage, f"SKIPPED: CarID {car_id} appeared in target before save.")
            return True

        direct_result = cpm1_clone_cars_core(
            email, password, [car], src_uid=None, tgt_token=tok, tgt_uid=uid,
            existing_tgt_cars=latest_target_cars, verify=False
        )
        if not direct_result.get("success"):
            reason = (f"Direct save API rejected CarID {car_id}; stage={direct_result.get('stage')}; "
                      f"error={str(direct_result.get('error', 'unknown'))[:180]}")
            if diagnostic is not None: diagnostic(stage, reason)
            return False

        # Confirm against the same GetAllCars2 inventory used by Pre-check.
        for verify_attempt in range(4):
            confirmed_cars = cpm1_get_cars(tok)
            if confirmed_cars is not None:
                confirmed_ids = set()
                for item in confirmed_cars:
                    if isinstance(item, dict):
                        raw_id = item.get('CarID', item.get('carID', item.get('carId', item.get('ID', item.get('id')))))
                        try: confirmed_ids.add(int(raw_id))
                        except (TypeError, ValueError): pass
                if int(car_id) in confirmed_ids:
                    if diagnostic is not None: diagnostic(stage, f"SUCCESS: CarID {car_id} saved and confirmed in GetAllCars2.")
                    return True
            if verify_attempt < 3:
                time.sleep(1)
        reason = f"CarID {car_id} save was not confirmed in GetAllCars2 after 4 checks."
        if diagnostic is not None: diagnostic(stage, reason)
        return False
    except Exception as exc:
        reason = f"{type(exc).__name__}: {str(exc)[:200]}"
        print(f"CPM1 unlock car {car_id} [{stage}]: {reason}")
        if diagnostic is not None: diagnostic(stage, reason)
        return False

def _cpm1_car_id_of(item):
    """CarID of a GetAllCars2 record, or None."""
    if not isinstance(item, dict):
        return None
    raw = item.get('CarID', item.get('carID', item.get('carId', item.get('ID', item.get('id')))))
    try:
        return int(raw)
    except (TypeError, ValueError):
        return None


def cpm1_read_target_status(email, password, token, fuid):
    """Fresh read of the target player's carIDnStatus list (the list the game
    uses to show cars in the garage). Returns {CarID: generatedID} for every
    entry whose status is owned (>0), or None when the record cannot be read."""
    try:
        key = abs(hash("cars-verify:" + str(email).lower())) % (10 ** 9)
        _bulk_nuker.save_token(key, token, email, password, "", fuid or "")
        if not _bulk_nuker.load(key, force=True):
            return None
        rec = _bulk_nuker.get_record(key, email) or {}
    except Exception as exc:
        print(f"cpm1_read_target_status: {type(exc).__name__}: {str(exc)[:120]}")
        return None
    if not rec:
        return None
    st = rec.get("carIDnStatus")
    if not isinstance(st, dict):
        return {}
    gens = st.get("carGeneratedIDs") or []
    stats = st.get("carStatus") or []
    owned = {}
    for cid, s in enumerate(stats):
        try:
            s = int(s)
        except (TypeError, ValueError):
            continue
        if s > 0:
            g = gens[cid] if cid < len(gens) else ''
            owned[cid] = '' if g is None else str(g)
    return owned


def cpm1_inject_cars_auto(email, password, car_ids, progress_callback=None, diagnostic=None,
                          include_source_ids=True):
    """Batch injection with strict verification.

    A CarID only counts as unlocked when BOTH are true on the target account:
      1. a car record with that CarID is returned by GetAllCars2, and
      2. the player's carIDnStatus list marks that CarID as owned with a
         matching generated ID (this list decides what the garage shows).

    Flow: verify every requested CarID -> save only car records that are
    missing -> repair the garage list only for IDs whose car record exists but
    whose garage entry is missing -> verify every requested CarID again.
    The final verification always runs, even when every save call reported
    success, and it alone decides the reported counts.
    """
    def diag(stage, msg):
        if diagnostic is not None:
            try:
                diagnostic(stage, msg)
            except Exception:
                pass

    requested_ids = []
    seen_requested = set()
    for raw_id in car_ids:
        try:
            cid = int(raw_id)
        except (TypeError, ValueError):
            diag("INPUT", f"Ignored invalid CarID value: {str(raw_id)[:60]}")
            continue
        if cid not in seen_requested:
            requested_ids.append(cid)
            seen_requested.add(cid)

    if not requested_ids:
        diag("INPUT", "No valid CarIDs were supplied; nothing changed.")
        if progress_callback:
            progress_callback(0, 0, 0, 0)
        return 0, 0

    # ── Target login ─────────────────────────────────────────────
    target_token, target_uid = verify_user(email, password)
    if not target_token:
        diag("TARGET_LOGIN", "Target account login failed before batch; no cars were changed.")
        if progress_callback:
            progress_callback(len(requested_ids), len(requested_ids), 0, len(requested_ids))
        return 0, len(requested_ids)

    # ── Source account: template + its CarIDs (so target matches source) ──
    template = None
    source_ids = set()
    if SOURCE_ACCOUNT[0] and SOURCE_ACCOUNT[1]:
        source_token, _source_uid = verify_user(*SOURCE_ACCOUNT)
        if source_token:
            status, body = cpm1_api(source_token, "GetAllCars2", None)
            if status == 200:
                try:
                    outer = json.loads(body)
                    raw_result = outer.get('result')
                    source_cars = json.loads(raw_result) if isinstance(raw_result, str) else raw_result
                except Exception as exc:
                    source_cars = None
                    diag("SOURCE_CARS_API", f"Invalid server response: {type(exc).__name__}: {str(exc)[:120]}")
                if isinstance(source_cars, list) and source_cars:
                    for c in source_cars:
                        cid = _cpm1_car_id_of(c)
                        if cid is not None and cid >= 0:
                            source_ids.add(cid)
                    tpl = max(source_cars, key=lambda c: (_cpm1_car_id_of(c) or 0) if isinstance(c, dict) else 0)
                    if isinstance(tpl, dict):
                        template = tpl
                else:
                    diag("SOURCE_CARS_API", "Source account returned no usable car templates.")
            else:
                diag("SOURCE_CARS_API", f"HTTP {status}: {_cpm1_short_response(body)}")
        else:
            diag("SOURCE_LOGIN", "Source account login failed; missing car records cannot be created.")
    else:
        diag("SOURCE_LOGIN", "Source account credentials are missing; missing car records cannot be created.")

    if include_source_ids and source_ids:
        extra = sorted(cid for cid in source_ids if cid not in seen_requested)
        if extra:
            requested_ids.extend(extra)
            seen_requested.update(extra)
            diag("SOURCE_PARITY", f"Added {len(extra)} CarIDs owned by the source but not in the request: {extra[:50]}")
    total_requested = len(requested_ids)

    # ── Helpers ──────────────────────────────────────────────────
    def build_cars(ids):
        built = []
        if template is None:
            return built
        for cid in ids:
            try:
                car = json.loads(json.dumps(template))
                car['CarID'] = cid
                if isinstance(car.get('texts'), list) and len(car['texts']) > 2:
                    car['texts'][2] = f'{target_uid[:8].upper()}_{cid}_HZ'
                if isinstance(car.get('Vynils'), dict):
                    car['Vynils']['CarID'] = cid
                built.append(car)
            except Exception as exc:
                diag("PREPARE", f"CarID {cid}: {type(exc).__name__}: {str(exc)[:120]}")
        return built

    def read_state():
        """One read of both lists. Returns None if the car list is unreadable."""
        cars = cpm1_get_cars(target_token)
        if cars is None:
            return None
        inv_ids, inv_gen = set(), {}
        for item in cars:
            cid = _cpm1_car_id_of(item)
            if cid is None:
                continue
            inv_ids.add(cid)
            try:
                g = cpm1_generated_id_from_car(item)
            except Exception:
                g = None
            if g:
                inv_gen[cid] = g
        owned = cpm1_read_target_status(email, password, target_token, target_uid)
        return {"cars": cars, "inv_ids": inv_ids, "inv_gen": inv_gen, "owned": owned}

    def classify(state, ids):
        """Split ids into (verified, missing_car_record, missing_garage_entry)."""
        verified, no_car, no_entry = [], [], []
        owned = state["owned"]
        for cid in ids:
            if cid not in state["inv_ids"]:
                no_car.append(cid)
                continue
            if owned is None:
                # Garage list unreadable this pass; car record alone is not proof.
                no_entry.append(cid)
                continue
            gen = owned.get(cid)
            car_gen = state["inv_gen"].get(cid)
            if gen is None or gen == '' or (car_gen and gen != car_gen):
                no_entry.append(cid)
            else:
                verified.append(cid)
        return verified, no_car, no_entry

    def verify_all(waits=3):
        """Verify every requested CarID, re-reading with short waits for server lag."""
        state, result = None, (list(), list(requested_ids), list())
        for check in range(waits):
            if check:
                time.sleep(2 * check)
            s = read_state()
            if s is None:
                continue
            state = s
            result = classify(s, requested_ids)
            if not result[1] and not result[2]:
                break
        return state, result

    def repair_garage_entries(state, ids):
        """Rewrite carIDnStatus so the given CarIDs are marked owned. Keeps every
        existing owned entry and every car record; no car record is re-saved."""
        owned = state["owned"] or {}
        entries = {}
        for cid, gen in owned.items():
            if gen:
                entries[cid] = gen
        for cid in state["inv_ids"]:
            gen = state["inv_gen"].get(cid) or owned.get(cid) or ''
            if gen:
                entries[cid] = gen
        for cid in ids:
            if cid not in entries:
                entries[cid] = state["inv_gen"].get(cid) or f'{target_uid[:8].upper()}_{cid}_HZ'
        sr = cpm1_save_car_status(target_token, target_uid, [[cid, gen] for cid, gen in sorted(entries.items())])
        if not sr.get("success"):
            diag("GARAGE_REPAIR", f"Garage list save failed: {str(sr.get('message', 'unknown'))[:160]}")
        return bool(sr.get("success"))

    # ── Initial verification of every requested CarID ────────────
    state, (verified, missing_car, missing_entry) = verify_all(waits=1)
    if state is None:
        diag("TARGET_EXISTING_CARS_CHECK", "Could not read target inventory; stopped to prevent duplicate writes.")
        if progress_callback:
            progress_callback(0, total_requested, 0, total_requested)
        return 0, total_requested
    if state["owned"] is None:
        diag("GARAGE_LIST", "Could not read the target garage list on the first pass; will retry.")
    already_ok = list(verified)
    diag("PRECHECK", f"{len(already_ok)} already verified; {len(missing_car)} missing car records; "
                     f"{len(missing_entry)} car records not shown in garage list.")
    if progress_callback:
        progress_callback(len(already_ok), total_requested, len(already_ok), 0)

    MAX_ROUNDS = 4
    for round_no in range(1, MAX_ROUNDS + 1):
        if not missing_car and not missing_entry:
            break

        # 1) Save only CarIDs whose car record is missing.
        if missing_car:
            cars_to_save = build_cars(missing_car)
            if not cars_to_save:
                diag("BATCH_SAVE", f"Round {round_no}: no source template available for {len(missing_car)} missing car records.")
            else:
                diag("BATCH_SAVE", f"Round {round_no}/{MAX_ROUNDS}: saving {len(cars_to_save)} missing car records.")
                base_done = total_requested - len(missing_car) - len(missing_entry)

                def report_core_progress(done, total, _base=base_done):
                    if progress_callback:
                        progress_callback(min(_base + done, total_requested), total_requested, _base, 0)
                try:
                    core_result = cpm1_clone_cars_core(
                        email, password, cars_to_save, src_uid=None,
                        tgt_token=target_token, tgt_uid=target_uid,
                        existing_tgt_cars=state["cars"], progress_cb=report_core_progress,
                        verify=False
                    )
                    if not core_result.get("success"):
                        diag(core_result.get("stage", "BATCH_SAVE"),
                             f"Round {round_no}: " + str(core_result.get("error", "Batch save failed"))[:200])
                except Exception as exc:
                    diag("BATCH_SAVE", f"Round {round_no}: {type(exc).__name__}: {str(exc)[:180]}")

        # 2) Verify every requested CarID (always, whatever the save call said).
        new_state, (verified, missing_car, missing_entry) = verify_all()
        if new_state is None:
            diag("VERIFY", f"Round {round_no}: could not read target inventory.")
            time.sleep(2)
            continue
        state = new_state

        # 3) Car record exists but garage list does not show it -> repair list only.
        if missing_entry and state["owned"] is not None:
            diag("GARAGE_REPAIR", f"Round {round_no}: {len(missing_entry)} CarIDs have a car record but are not in the garage list; repairing list: {missing_entry[:50]}")
            if repair_garage_entries(state, missing_entry):
                new_state, (verified, missing_car, missing_entry) = verify_all()
                if new_state is not None:
                    state = new_state

        diag("VERIFY", f"Round {round_no}: {len(verified)}/{total_requested} verified; "
                       f"{len(missing_car)} missing car records; {len(missing_entry)} missing garage entries.")
        if progress_callback:
            progress_callback(len(verified), total_requested, len(verified), 0)
        if missing_car or missing_entry:
            time.sleep(2)

    # ── Final authoritative verification (always runs) ───────────
    final_state, (verified, missing_car, missing_entry) = verify_all()
    if final_state is None:
        final_state = state
        verified, missing_car, missing_entry = classify(state, requested_ids)
        diag("FINAL_COUNT", "Could not re-read final inventory; using the last successful read.")

    garage_list_readable = final_state["owned"] is not None
    if not garage_list_readable:
        # Garage list could not be read at all: count car records only and say so.
        verified = [cid for cid in requested_ids if cid in final_state["inv_ids"]]
        missing_entry = []
        diag("FINAL_COUNT", "Garage list could not be read; counts are based on car records only.")

    verified_set = set(verified)
    failed_ids = [cid for cid in requested_ids if cid not in verified_set]
    newly_added = [cid for cid in verified if cid not in set(already_ok)]
    for cid in newly_added:
        diag("TARGET_DIRECT_SAVE", f"SUCCESS: CarID {cid} confirmed in car records and garage list.")
    for cid in missing_car:
        diag("FINAL_COUNT", f"CarID {cid}: car record still missing after {MAX_ROUNDS} rounds.")
    for cid in missing_entry:
        diag("FINAL_COUNT", f"CarID {cid}: car record exists but garage list does not show it.")

    if source_ids:
        src_missing = sorted(cid for cid in source_ids if cid not in verified_set)
        diag("SOURCE_PARITY", f"Source owns {len(source_ids)} CarIDs; target verified {len(source_ids) - len(src_missing)}"
                              + (f"; missing from target: {src_missing[:50]}" if src_missing else "; all present."))

    success_count = len(verified)
    fail_count = total_requested - success_count
    owned_count = len(final_state["owned"]) if garage_list_readable else "unknown"
    diag("FINAL_COUNT", f"Car records: {len(final_state['inv_ids'])} unique CarIDs; garage list owned entries: {owned_count}; "
                        f"{success_count}/{total_requested} requested IDs verified.")
    diag("SUMMARY", f"requested={total_requested}; already_present={len(already_ok)}; newly_added_confirmed={len(newly_added)}; "
                    f"failed_or_unconfirmed={fail_count}" + (f"; missing_ids={failed_ids[:50]}" if failed_ids else ""))
    if progress_callback:
        progress_callback(total_requested, total_requested, success_count, fail_count)
    return success_count, fail_count

# ═══════════════════════════════════════════════════════════
# 🌐 HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════

nuker = CPMNuker()

def run_async(coro):
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)

user_sessions = {}
user_states = {}
banned_users = set()
user_logs = []
total_users = set()
saved_accounts = {}
user_cpm_version = {}

# ═══════════════════════════════════════════════════════════
# 📢 ADMIN NOTIFICATION FUNCTION
# ═══════════════════════════════════════════════════════════

def notify_admins(message_text, parse_mode='Markdown'):
    for admin_id in ADMIN_IDS:
        try:
            bot.send_message(admin_id, f"📢 **New Notification**\n━━━━━━━━━━━━━━━━━━━━━\n{message_text}", parse_mode=parse_mode)
        except Exception as e:
            print(f"Failed to notify admin {admin_id}: {e}")

# ═══════════════════════════════════════════════════════════
# 🔑 TIME KEY FUNCTIONS
# ═══════════════════════════════════════════════════════════

def generate_time_key():
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choices(chars, k=16))

def create_time_key(duration_hours: int, created_by: int) -> str:
    key = generate_time_key()
    TIME_KEYS[key] = {
        "expires": datetime.now() + timedelta(hours=duration_hours),
        "duration": duration_hours,
        "used": False,
        "user_id": None,
        "created_by": created_by,
        "created_at": datetime.now(),
        "key_type": "time"
    }
    return key

def use_time_key(key: str, user_id: int) -> Tuple[bool, str]:
    if key not in TIME_KEYS:
        return False, "Key not found"
    
    key_data = TIME_KEYS[key]
    
    # Check if expired
    if datetime.now() > key_data["expires"]:
        return False, "Key has expired"
    
    # If key was used before
    if key_data["used"]:
        # Check: same user who used it before
        if key_data["user_id"] == user_id:
            return True, "Key is still valid for you"
        else:
            return False, "Key already used by another user"
    
    # First time using this key
    key_data["used"] = True
    key_data["user_id"] = user_id
    return True, "Key activated successfully"

def get_time_key_info(key: str) -> Dict[str, Any]:
    if key not in TIME_KEYS:
        return None
    return TIME_KEYS[key]

# ═══════════════════════════════════════════════════════════
# 📋 FORMATTING FUNCTIONS
# ═══════════════════════════════════════════════════════════

def format_account_info(info: Dict[str, Any]) -> str:
    if not info.get("ok"):
        return "❌ **Cannot load account data**"
    return f"""
📊 **Account Info**
━━━━━━━━━━━━━━━━━━━━━
👤 **Name:** `{info.get('name', 'Unknown')}`
🆔 **ID:** `{info.get('localID', 'Unknown')}`
📧 **Email:** `{info.get('email', 'Unknown')}`
💰 **Money:** `{info.get('money', 0):,}`
💎 **Coins:** `{info.get('coin', 0):,}`
━━━━━━━━━━━━━━━━━━━━━
"""

def get_text(chat_id, key, **kwargs):
    # All English text only
    texts = {
        "welcome": "☠️ **CPM-ECO TOOL BOT** ☠️\n🔥 **HACKER TOOL** 🔥\n━━━━━━━━━━━━━━━━━━━━━\n🔐 Welcome!\n📌 Choose activation method:\n━━━━━━━━━━━━━━━━━━━━━\n🔑 Normal Key\n⏰ Time Key",
        "cpm1_section": "☠️☠️☠️ **CPM-ECO TOOL BOT** ☠️☠️☠️\n━━━━━━━━━━━━━━━━━━━━━\n📱 **Activation Menu**",
        "cpm2_section": "☠️☠️☠️ **CPM-ECO TOOL BOT** ☠️☠️☠️\n━━━━━━━━━━━━━━━━━━━━━\n🎮 **Activation Menu**",
        "back": "🔙 Back",
        "not_logged": "❌ **Not logged in!** Use /start",
        "not_logged_short": "❌ **Not logged in!**",
        "login_cpm_success": "✅ **Logged in to CPM1!**",
        "login_cpm_fail": "❌ **Login failed!**",
        "login_cpm2_success": "✅ **Logged in to CPM2!**",
        "login_cpm2_fail": "❌ **Login failed!**",
        "key_success": "✅ **Activated!**",
        "wrong_key": "❌ Invalid key!",
        "key_title": "🔑 **Enter activation key:**",
        "enter_pass": "☠️ **Enter password:**",
        "email_prompt": "☠️ **Selected {section}**\n━━━━━━━━━━━━━━━━━━━━━\n📧 **Enter email:**",
        "king_email_prompt": "👑 **Enter CPM1 email:**",
        "king_pass_prompt": "☠️ **Enter CPM1 password:**",
        "king_rank_success": "✅ {msg}",
        "king_rank_fail": "❌ {msg}",
        "money_added": "✅ **Added {amount}!**",
        "money_fail": "❌ **Failed!**",
        "id_changed": "✅ **ID changed to `{new_id}`**",
        "id_fail": "❌ **Failed!**",
        "email_changed": "✅ **Email changed to `{new_email}`**",
        "email_fail": "❌ **Failed!**",
        "pass_changed": "✅ **Password changed!**",
        "pass_fail": "❌ **Failed!**",
        "clone_success": "✅ **Clone done!**\n🚗 {success}/{total} cars",
        "clone_fail": "❌ **Clone failed!**\n💀 {error}",
        "unlock_cars_done": "✅ **Cars unlocked!**",
        "unlock_cars_fail": "❌ **Failed to unlock cars!**",
        "unlock_cars_auto_done": "✅ **Verified {success}/{total} cars in garage!**",
        "logout": "🚪 **Logged out**",
        "start_normal_key": "🔑 Normal Key",
        "start_time_key": "⏰ Time Key",
        "main_cpm1": "📱 CPM1",
        "main_cpm2": "🎮 CPM2",
        "cpm1_change_email_btn": "🔵 Change Email",
        "cpm1_change_pass_btn": "🟡 Change Password",
        "cpm1_clone_btn": "📋 Clone Account",
        "cpm1_unlock_cars_btn": "🚗 Unlock Cars",
        "cpm1_w16_btn": "⚡ W16 Engine",
        "cpm1_horns_btn": "📯 Horns",
        "cpm1_fuel_btn": "⛽ Unlimited Fuel",
        "cpm1_damage_btn": "🛡️ Disable Damage",
        "cpm1_smoke_btn": "💨 Smoke",
        "cpm1_rank_btn": "👑 King Rank (Advanced)",
        "cpm1_fix_btn": "🔧 Fix Account",
        "cpm1_change_id_btn": "🆔 Change ID",
        "cpm1_money_btn": "💰 Add Money",
        "cpm1_coin_btn": "💎 Add Coins",
        "cpm1_unlock_animations_btn": "🎭 Unlock Animations",
        "cpm1_unlock_wheels_btn": "🛞 Unlock Wheels",
        "cpm1_unlock_houses_btn": "🏠 Unlock Houses",
        "cpm1_complete_levels_btn": "🏆 Complete Levels",
        "cpm1_unlock_equip_male_btn": "👨 Unlock Male Equip",
        "cpm1_unlock_equip_female_btn": "👩 Unlock Female Equip",
        "cpm1_ultimate_btn": "💀 Ultimate Unlock",
        "cpm2_king_rank_btn": "👑 King Rank CPM2",
        "cpm2_generate_btn": "🎲 Generate Full Account",
        "admin_panel": "👑 **Admin Panel**",
        "not_admin": "❌ **Admins only!**",
        "refresh_account": "🔄 Refresh Info",
        "unlock_cars_auto_confirm": "🤖 **Auto Injection (1-270)**\n⚡ Ready to inject 270 cars.\n📌 Confirm?",
        "unlock_cars_auto_yes": "✅ Confirm",
        "unlock_cars_auto_cancel": "❌ Cancel",
        "unlock_cars_manual_prompt": "🖐️ **Manual Injection**\n📌 Enter Car ID:",
        "unlock_cars_prompt": "🚗 **Unlock CPM1 Cars**\n━━━━━━━━━━━━━━━━━━━━━\n📧 Email: `{email}`\n\n📌 Choose injection type:",
        "time_key_title": "⏰ **Enter Time Key:**"
    }
    
    text = texts.get(key, f"Missing text: {key}")
    if kwargs:
        try:
            text = text.format(**kwargs)
        except:
            pass
    return text

def is_admin(chat_id):
    return chat_id in ADMIN_IDS

def is_banned(chat_id):
    return chat_id in banned_users

def add_log(chat_id, action):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    user_logs.append(f"[{timestamp}] User {chat_id}: {action}")
    if len(user_logs) > 100:
        user_logs.pop(0)

def save_account(chat_id, email, password, player_id=None, name=None):
    if chat_id not in saved_accounts:
        saved_accounts[chat_id] = []
    account_data = {
        "email": email,
        "password": password,
        "player_id": player_id,
        "name": name,
        "saved_at": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    for acc in saved_accounts[chat_id]:
        if acc["email"] == email:
            acc.update(account_data)
            return
    saved_accounts[chat_id].append(account_data)

def check_subscription(chat_id):
    # Channel subscription verification disabled.
    return True

def subscription_required(message):
    chat_id = message.chat.id
    markup = types.InlineKeyboardMarkup(row_width=1)
    btn1 = types.InlineKeyboardButton("📢 Subscribe to Channel", url=CHANNEL_LINK)
    btn2 = types.InlineKeyboardButton("🔄 Check Subscription", callback_data="check_sub")
    markup.add(btn1, btn2)
    bot.send_message(chat_id, "❌ **You must subscribe to the channel first!**\n\n📢 **Channel:** [markmwehehe](https://t.me/markmwehehe)", reply_markup=markup, parse_mode='Markdown')

def refresh_account_data(chat_id):
    """Force refresh account data for a user"""
    if chat_id not in user_sessions or not user_sessions[chat_id].get('logged_in'):
        return False, "Not logged in"
    
    web_uid = user_sessions[chat_id].get('web_uid')
    if not web_uid:
        return False, "No web UID"
    
    email = user_sessions[chat_id].get('email')
    if not email:
        return False, "No email"
    
    try:
        # Delete local cache
        ck = nuker._ck(web_uid, email)
        if ck in nuker.cache:
            del nuker.cache[ck]
        
        # Load fresh data from server
        success = run_async(nuker.load_account(web_uid, force=True))
        if success:
            return True, "Data refreshed successfully"
        else:
            return False, "Failed to load data from server"
    except Exception as e:
        return False, f"Error: {str(e)}"

# ═══════════════════════════════════════════════════════════
# 🎨 KEYBOARDS
# ═══════════════════════════════════════════════════════════

def create_start_keyboard(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton("🔑 Normal Key", callback_data="normal_key")
    btn2 = types.InlineKeyboardButton("⏰ Time Key", callback_data="time_key")
    markup.row(btn1, btn2)
    return markup

def create_main_keyboard(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton("📱 CPM1", callback_data="section_cpm1")
    btn2 = types.InlineKeyboardButton("🎮 CPM2", callback_data="section_cpm2")
    btn_create = types.InlineKeyboardButton("🆕 Create Account", callback_data="cpm1_create_account")
    btn3 = types.InlineKeyboardButton("🚪 Logout", callback_data="logout")
    if is_admin(chat_id):
        btn_admin = types.InlineKeyboardButton("👑 Admin Panel", callback_data="admin_panel")
        markup.row(btn_admin)
    markup.row(btn1, btn2)
    markup.row(btn_create)
    markup.row(btn3)
    return markup

def create_cpm1_keyboard(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn0 = types.InlineKeyboardButton("🆕 Create Account", callback_data="cpm1_create_account")
    btn1 = types.InlineKeyboardButton("📧 Change Email", callback_data="cpm1_change_email")
    btn2 = types.InlineKeyboardButton("🟡 Change Password", callback_data="cpm1_change_pass")
    btn_bulk = types.InlineKeyboardButton("📦 Bulk Clone", callback_data="cpm1_bulk_clone")
    btn4 = types.InlineKeyboardButton("🚗 Unlock Cars", callback_data="cpm1_unlock_cars")
    btn_export_cars = types.InlineKeyboardButton("📄 Export Car Data", callback_data="cpm1_export_car_data")
    btn_add_chrome = types.InlineKeyboardButton("🎨 Chrome — Car Designs", callback_data="cpm1_add_chrome")
    btn_stock_chrome = types.InlineKeyboardButton("✨ Chrome — Stock Cars", callback_data="cpm1_stock_chrome")
    btn_calipers_chrome = types.InlineKeyboardButton("🛞 Calipers Chrome", callback_data="cpm1_add_calipers_chrome")
    btn_window_chrome = types.InlineKeyboardButton("🪟 Window Chrome", callback_data="cpm1_add_window_chrome")
    btn_rims_chrome = types.InlineKeyboardButton("💿 Rims Chrome", callback_data="cpm1_add_rims_chrome")
    btn_headlight_chrome = types.InlineKeyboardButton("🔦 Headlight Chrome", callback_data="cpm1_add_headlight_chrome")
    btn5 = types.InlineKeyboardButton("⚡ W16 Engine", callback_data="cpm1_w16")
    btn6 = types.InlineKeyboardButton("📯 Horns", callback_data="cpm1_horns")
    btn7 = types.InlineKeyboardButton("⛽ Unlimited Fuel", callback_data="cpm1_fuel")
    btn8 = types.InlineKeyboardButton("🛡️ Disable Damage", callback_data="cpm1_damage")
    btn9 = types.InlineKeyboardButton("💨 Smoke", callback_data="cpm1_smoke")
    btn10 = types.InlineKeyboardButton("👑 King Rank", callback_data="cpm1_rank_advanced")
    btn11 = types.InlineKeyboardButton("🔧 Fix Account", callback_data="cpm1_fix")
    btn12 = types.InlineKeyboardButton("🆔 Change ID", callback_data="cpm1_change_id")
    btn13 = types.InlineKeyboardButton("💰 Add Money", callback_data="cpm1_money")
    btn14 = types.InlineKeyboardButton("💎 Add Coins", callback_data="cpm1_coin")
    btn15 = types.InlineKeyboardButton("🎭 Unlock Animations", callback_data="cpm1_unlock_animations")
    btn16 = types.InlineKeyboardButton("🛞 Unlock Wheels", callback_data="cpm1_unlock_wheels")
    btn17 = types.InlineKeyboardButton("🏠 Unlock Houses", callback_data="cpm1_unlock_houses")
    btn18 = types.InlineKeyboardButton("🏆 Complete Levels", callback_data="cpm1_complete_levels")
    btn19 = types.InlineKeyboardButton("👨 Unlock Male Equip", callback_data="cpm1_unlock_equip_male")
    btn20 = types.InlineKeyboardButton("👩 Unlock Female Equip", callback_data="cpm1_unlock_equip_female")
    btn21 = types.InlineKeyboardButton("💀 Ultimate Unlock", callback_data="cpm1_ultimate")
    btn22 = types.InlineKeyboardButton("🔄 Refresh Info", callback_data="refresh_account")
    btn23 = types.InlineKeyboardButton("🔙 Back", callback_data="back_main")
    markup.row(btn0)
    markup.row(btn1, btn2)
    markup.row(btn4)
    markup.row(btn_bulk)
    markup.row(btn_export_cars)
    markup.row(btn_add_chrome)
    markup.row(btn_stock_chrome)
    markup.row(btn_calipers_chrome)
    markup.row(btn_window_chrome)
    markup.row(btn_rims_chrome)
    markup.row(btn_headlight_chrome)
    markup.row(btn5, btn6)
    markup.row(btn7, btn8)
    markup.row(btn9, btn10)
    markup.row(btn11, btn12)
    markup.row(btn13, btn14)
    markup.row(btn15, btn16)
    markup.row(btn17, btn18)
    markup.row(btn19, btn20)
    markup.row(btn21)
    markup.row(types.InlineKeyboardButton("🎨 CPM1 Vinyl Lab", callback_data="vinyl_lab"))
    markup.row(btn22)
    markup.row(btn23)
    return markup

def create_cpm2_keyboard(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=1)
    btn1 = types.InlineKeyboardButton("👑 King Rank CPM2", callback_data="cpm2_king_rank")
    btn2 = types.InlineKeyboardButton("🎲 Generate Account", callback_data="cpm2_generate")
    btn3 = types.InlineKeyboardButton("🔙 Back", callback_data="back_main")
    markup.row(btn1)
    markup.row(btn2)
    markup.row(btn3)
    return markup

def create_unlock_cars_keyboard(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton("🖐️ Manual Injection", callback_data="unlock_manual")
    btn2 = types.InlineKeyboardButton("🤖 Auto Injection (1-270)", callback_data="unlock_auto")
    btn3 = types.InlineKeyboardButton("🔙 Back", callback_data="back_cpm1")
    markup.row(btn1, btn2)
    markup.row(btn3)
    return markup

def create_unlock_auto_confirm_keyboard(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton("✅ Confirm", callback_data="unlock_auto_confirm")
    btn2 = types.InlineKeyboardButton("❌ Cancel", callback_data="unlock_auto_cancel")
    markup.row(btn1, btn2)
    return markup

def create_admin_keyboard(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton("📊 Stats", callback_data="admin_stats")
    btn2 = types.InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")
    btn3 = types.InlineKeyboardButton("🔑 Manage Keys", callback_data="admin_keys")
    btn4 = types.InlineKeyboardButton("⏰ Time Keys", callback_data="admin_time_keys")
    btn5 = types.InlineKeyboardButton("📊 Key Stats", callback_data="admin_key_stats")
    btn6 = types.InlineKeyboardButton("👥 Key Users", callback_data="admin_key_users")
    btn7 = types.InlineKeyboardButton("🔄 Refresh All", callback_data="admin_refresh_all")
    btn8 = types.InlineKeyboardButton("🚫 Ban", callback_data="admin_ban")
    btn9 = types.InlineKeyboardButton("✅ Unban", callback_data="admin_unban")
    btn10 = types.InlineKeyboardButton("📝 Logs", callback_data="admin_logs")
    btn11 = types.InlineKeyboardButton("💾 Saved Accounts", callback_data="admin_saved")
    btn12 = types.InlineKeyboardButton("⚙️ Toggle Status", callback_data="admin_status")
    btn13 = types.InlineKeyboardButton("🔙 Back", callback_data="back_main")
    markup.row(btn1, btn2)
    markup.row(btn3, btn4)
    markup.row(btn5, btn6)
    markup.row(btn7, btn8)
    markup.row(btn9, btn10)
    markup.row(btn11, btn12)
    markup.row(types.InlineKeyboardButton("🤖 AI API Keys", callback_data="ai_keys_menu"),
               types.InlineKeyboardButton("🧩 Character Prompt", callback_data="ai_prompt_menu"))
    markup.row(btn13)
    return markup

# ═══════════════════════════════════════════════════════════
# 📱 SECTION FUNCTIONS
# ═══════════════════════════════════════════════════════════

def get_web_uid(telegram_id):
    return int(str(telegram_id)[:12])

def show_cpm1_menu(chat_id, message=None, force_refresh=False):
    if chat_id not in user_sessions or not user_sessions[chat_id].get('logged_in') or user_sessions[chat_id].get('version') != "1":
        bot.send_message(chat_id, "❌ **You must login to CPM1 first!**", parse_mode='Markdown')
        return
    
    web_uid = user_sessions[chat_id].get('web_uid')
    if not web_uid:
        bot.send_message(chat_id, "❌ **Session expired! Login again.**", parse_mode='Markdown')
        return
    
    # If refresh is requested, clear cache and load fresh data
    if force_refresh:
        email = user_sessions[chat_id].get('email')
        if email:
            ck = nuker._ck(web_uid, email)
            if ck in nuker.cache:
                del nuker.cache[ck]
        run_async(nuker.load_account(web_uid, force=True))
    
    info = run_async(nuker.get_account_info(web_uid))
    info_text = format_account_info(info)
    
    full_text = f"{info_text}\n{get_text(chat_id, 'cpm1_section')}"
    
    if message:
        try:
            bot.edit_message_text(full_text, chat_id, message.message_id, reply_markup=create_cpm1_keyboard(chat_id), parse_mode='Markdown')
        except:
            bot.send_message(chat_id, full_text, reply_markup=create_cpm1_keyboard(chat_id), parse_mode='Markdown')
    else:
        bot.send_message(chat_id, full_text, reply_markup=create_cpm1_keyboard(chat_id), parse_mode='Markdown')

def section_cpm1(message):
    chat_id = message.chat.id
    if chat_id not in user_sessions:
        user_sessions[chat_id] = {}
    if user_sessions[chat_id].get('logged_in') and user_sessions[chat_id].get('version') == "1":
        show_cpm1_menu(chat_id)
        return
    bot.send_message(chat_id, "🔐 **Login to CPM1**\n━━━━━━━━━━━━━━━━━━━━━\n📌 Login first to access activations.\n━━━━━━━━━━━━━━━━━━━━━\n📧 **Enter CPM1 email:**", parse_mode='Markdown')
    user_cpm_version[chat_id] = "1"
    bot.register_next_step_handler(message, get_email)

def section_cpm2(message):
    chat_id = message.chat.id
    if chat_id not in user_sessions:
        user_sessions[chat_id] = {}
    if user_sessions[chat_id].get('logged_in') and user_sessions[chat_id].get('version') == "2":
        bot.send_message(chat_id, get_text(chat_id, "cpm2_section"), reply_markup=create_cpm2_keyboard(chat_id), parse_mode='Markdown')
        return
    bot.send_message(chat_id, "🔐 **Login to CPM2**\n━━━━━━━━━━━━━━━━━━━━━\n📌 Login first to access activations.\n━━━━━━━━━━━━━━━━━━━━━\n📧 **Enter CPM2 email:**", parse_mode='Markdown')
    user_cpm_version[chat_id] = "2"
    bot.register_next_step_handler(message, get_email)

def admin_panel(message):
    chat_id = message.chat.id
    if not is_admin(chat_id):
        bot.send_message(chat_id, get_text(chat_id, "not_admin"), parse_mode='Markdown')
        return
    markup = create_admin_keyboard(chat_id)
    bot.send_message(chat_id, get_text(chat_id, "admin_panel"), reply_markup=markup, parse_mode='Markdown')

# ═══════════════════════════════════════════════════════════
# 🚀 BOT COMMANDS
# ═══════════════════════════════════════════════════════════

@bot.message_handler(commands=['garageinfo'])
def garageinfo_command(message):
    """Read-only export of the logged-in CPM1 garage."""
    chat_id = message.chat.id
    session = user_sessions.get(chat_id, {})

    if is_banned(chat_id):
        bot.send_message(chat_id, "🚫 You are banned.")
        return

    if not session.get("logged_in") or session.get("version") != "1":
        bot.send_message(chat_id, "❌ Login to your CPM1 account first, then run /garageinfo.")
        return

    email = session.get("email")
    password = session.get("password")
    if not email or not password:
        bot.send_message(chat_id, "❌ CPM1 login details are missing. Please log in again.")
        return

    status = bot.send_message(chat_id, "⏳ Reading your CPM1 garage. No cars will be changed.")
    try:
        payload, error = cpm1_export_garage_json(email, password)
        if error:
            bot.edit_message_text("❌ " + html.escape(error), chat_id, status.message_id)
            return

        raw = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        document = io.BytesIO(raw)
        document.name = "garage_info.json"
        bot.send_document(
            chat_id,
            document,
            caption=(
                f"✅ Read-only garage export complete. Cars: {payload['cars_count']}\n"
                "Contains raw car fields for debugging. Keep this file private."
            )
        )
        bot.delete_message(chat_id, status.message_id)
    except Exception as exc:
        print(f"/garageinfo error for {chat_id}: {exc}")
        try:
            bot.edit_message_text(
                "❌ Garage export failed. Check the bot console logs.",
                chat_id, status.message_id
            )
        except Exception:
            bot.send_message(chat_id, "❌ Garage export failed. Check the bot console logs.")


@bot.message_handler(commands=['playerdata'])
def playerdata_command(message):
    """Export the currently logged-in user's CPM1 player record as JSON."""
    chat_id = message.chat.id
    session = user_sessions.get(chat_id, {})

    if is_banned(chat_id):
        bot.send_message(chat_id, "🚫 You are banned.")
        return
    if not session.get("logged_in") or session.get("version") != "1":
        bot.send_message(chat_id, "❌ Login to your CPM1 account first, then run /playerdata.")
        return

    web_uid = session.get("web_uid")
    email = session.get("email")
    if not web_uid or not email:
        bot.send_message(chat_id, "❌ Your CPM1 session is missing account details. Please log in again.")
        return

    status = bot.send_message(chat_id, "⏳ Loading your latest CPM1 player data…")
    try:
        # Force a fresh server load rather than exporting a potentially stale cache.
        ck = nuker._ck(web_uid, email)
        if ck in nuker.cache:
            del nuker.cache[ck]
        loaded = run_async(nuker.load_account(web_uid, force=True))
        if not loaded:
            bot.edit_message_text(
                "❌ Could not load player data from the CPM1 server. Check the login and try again.",
                chat_id, status.message_id
            )
            return

        record = nuker.get_record(web_uid, email)
        if not isinstance(record, dict) or not record:
            bot.edit_message_text("❌ The server returned no readable player record.", chat_id, status.message_id)
            return

        # Export only the player's game record; never include auth tokens or passwords.
        export_data = {
            "source": "CPM1 GetPlayerRecords3",
            "exported_at_utc": datetime.utcnow().isoformat(timespec="seconds") + "Z",
            "field_count": len(record),
            "player_data": record,
        }
        payload = json.dumps(export_data, ensure_ascii=False, indent=2, default=str).encode("utf-8")
        document = io.BytesIO(payload)
        document.name = "cpm1_playerdata.json"
        bot.send_document(
            chat_id, document,
            caption=("✅ Fresh CPM1 player-data dump attached.\n"
                     "It contains your game record only, not your password or auth token. "
                     "Keep it private before sharing it for debugging.")
        )
        bot.delete_message(chat_id, status.message_id)
    except Exception as exc:
        print(f"/playerdata error for {chat_id}: {exc}")
        try:
            bot.edit_message_text("❌ Failed to export player data. Check the bot console logs.", chat_id, status.message_id)
        except Exception:
            bot.send_message(chat_id, "❌ Failed to export player data. Check the bot console logs.")


@bot.message_handler(commands=['start'])
def start(message):
    chat_id = message.chat.id
    if is_banned(chat_id):
        bot.send_message(chat_id, "🚫 **You are banned!**", parse_mode='Markdown')
        return
    total_users.add(chat_id)
    if not check_subscription(chat_id):
        subscription_required(message)
        return
    if chat_id in user_sessions:
        user_sessions[chat_id] = {}
    markup = create_start_keyboard(chat_id)
    bot.send_message(chat_id, get_text(chat_id, "welcome"), reply_markup=markup, parse_mode='Markdown')

@bot.message_handler(commands=['menu'])
def menu_command(message):
    chat_id = message.chat.id
    if is_banned(chat_id):
        return
    if not check_subscription(chat_id):
        subscription_required(message)
        return
    if chat_id not in user_sessions or not user_sessions[chat_id].get('logged_in'):
        bot.send_message(chat_id, get_text(chat_id, "not_logged"), parse_mode='Markdown')
        return
    bot.send_message(chat_id, "☠️☠️☠️ **CPM-ECO TOOL BOT** ☠️☠️☠️\n🔥 **HACKER TOOL** 🔥\n━━━━━━━━━━━━━━━━━━━━━\n📱 **CPM1** - Advanced CPM1 activations\n🎮 **CPM2** - King Rank & Account Generation\n━━━━━━━━━━━━━━━━━━━━━\n💡 Choose the appropriate section below:", reply_markup=create_main_keyboard(chat_id), parse_mode='Markdown')

@bot.message_handler(commands=['admin'])
def admin_command(message):
    chat_id = message.chat.id
    
    try:
        user = bot.get_chat(chat_id)
        username = user.username or "No username"
        first_name = user.first_name or "Unknown"
    except:
        username = "Unknown"
        first_name = "Unknown"
    
    notify_admins(
        f"👑 **/admin command used**\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 Name: `{first_name}`\n"
        f"🆔 Username: @{username}\n"
        f"🆔 ID: `{chat_id}`\n"
        f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    
    if not is_admin(chat_id):
        bot.send_message(chat_id, get_text(chat_id, "not_admin"), parse_mode='Markdown')
        return
    
    markup = create_admin_keyboard(chat_id)
    bot.send_message(chat_id, get_text(chat_id, "admin_panel"), reply_markup=markup, parse_mode='Markdown')

# ═══════════════════════════════════════════════════════════
# 🎯 CALLBACK HANDLER
# ═══════════════════════════════════════════════════════════

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    chat_id = call.message.chat.id
    data = call.data

    # OpenRouter key/prompt management is admin-only and handled before normal
    # subscription checks so the owner can configure the service at any time.
    if data.startswith("ai_"):
        if not is_admin(chat_id):
            bot.answer_callback_query(call.id, "Admin only", show_alert=True)
            return
        bot.answer_callback_query(call.id)
        if data == "ai_keys_menu":
            m = types.InlineKeyboardMarkup(row_width=2)
            m.row(types.InlineKeyboardButton("➕ Add URL=API KEY", callback_data="ai_key_add"),
                  types.InlineKeyboardButton("📋 List keys", callback_data="ai_key_list"))
            m.row(types.InlineKeyboardButton("🗑 Remove a key", callback_data="ai_key_remove"),
                  types.InlineKeyboardButton("🔙 Admin", callback_data="ai_admin_back"))
            bot.send_message(chat_id, "<b>OpenRouter API key manager</b>", reply_markup=m, parse_mode="HTML")
        elif data == "ai_key_add":
            _AI_ADMIN_STATE[chat_id] = "add_key"
            bot.send_message(chat_id, "Send your OpenRouter API key (starts with <code>sk-or-</code>). It will be stored in the bot's local SQLite database.", parse_mode="HTML")
        elif data == "ai_key_list":
            rows = _ai_list_keys()
            if not rows:
                bot.send_message(chat_id, "No AI keys configured yet. Add one using URL=API KEY.")
            else:
                bot.send_message(chat_id, "<b>Configured AI keys</b>\n" + "\n".join(f"{i}. <code>{html.escape(url)}</code> — <code>{html.escape(mask)}</code>" for i,(url,mask) in enumerate(rows,1)), parse_mode="HTML")
        elif data == "ai_key_remove":
            _AI_ADMIN_STATE[chat_id] = "remove_key"
            bot.send_message(chat_id, "Send the key number to remove.")
        elif data == "ai_prompt_menu":
            _AI_ADMIN_STATE[chat_id] = "set_prompt"
            bot.send_message(chat_id, "Send the character/shape prompt. It guides how the vision model represents image parts as Unicode vinyl glyphs. Send /defaultprompt to restore the default.")
        elif data == "ai_admin_back":
            bot.send_message(chat_id, get_text(chat_id, "admin_panel"), reply_markup=create_admin_keyboard(chat_id), parse_mode="Markdown")
        elif data.startswith("ai_car_"):
            _ai_handle_car_selection(call)
        return

    if is_banned(chat_id):
        bot.answer_callback_query(call.id, "🚫 Banned!", show_alert=True)
        return

    if data not in ["check_sub", "normal_key", "time_key"]:
        if not check_subscription(chat_id):
            subscription_required(call.message)
            return

    try:
        bot.delete_message(chat_id, call.message.message_id)
    except:
        pass

    # ====== Subscription ======
    if data == "check_sub":
        if check_subscription(chat_id):
            bot.send_message(chat_id, "✅ **Verified! You are subscribed**", parse_mode='Markdown')
            start(call.message)
        else:
            subscription_required(call.message)
        return

    # ====== Keys ======
    if data == "normal_key":
        bot.answer_callback_query(call.id, "🔑 Activating...")
        bot.send_message(chat_id, get_text(chat_id, "key_title"), parse_mode='Markdown')
        bot.register_next_step_handler(call.message, check_key)
        return

    if data == "time_key":
        bot.answer_callback_query(call.id, "⏰ Enter time key...")
        bot.send_message(chat_id, "⏰ **Enter your Time Key:**\n━━━━━━━━━━━━━━━━━━━━━\n📌 This key will give you access for a specific duration.", parse_mode='Markdown')
        bot.register_next_step_handler(call.message, check_time_key)
        return

    # ====== Sections ======
    if data == "section_cpm1":
        section_cpm1(call.message)
        return
    if data == "section_cpm2":
        section_cpm2(call.message)
        return
    if data == "back_main":
        menu_command(call.message)
        return

    # ====== CPM1 Vinyl Lab ======
    if data == "vinyl_lab" or data.startswith("vinyl_"):
        _xv_handle_callback(call)
        return

    # ====== CPM1 ======
    web_uid = get_web_uid(chat_id)

    if data == "cpm1_stock_chrome":
        sess = user_sessions.get(chat_id) or {}
        if not sess.get("logged_in") or sess.get("version") != "1":
            bot.answer_callback_query(call.id, "Log in to CPM1 first", show_alert=True)
            return
        m = types.InlineKeyboardMarkup(row_width=2)
        m.row(
            types.InlineKeyboardButton("🚘 All Cars", callback_data="cpm1_stock_chrome_all"),
            types.InlineKeyboardButton("🚗 One Car", callback_data="cpm1_stock_chrome_one"),
        )
        m.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_stock_chrome_cancel"))
        bot.send_message(chat_id, "✨ *Chrome — Stock Cars*\\nChoose which cars to modify:", reply_markup=m, parse_mode="Markdown")
        return

    if data == "cpm1_stock_chrome_cancel":
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Cancelled")
        bot.send_message(chat_id, "Stock Cars Chrome cancelled.")
        return

    if data == "cpm1_stock_chrome_all":
        user_states[chat_id] = {"cpm1_stock_chrome_mode": "all"}
        bot.send_message(chat_id, "Choose stock-car chrome colour:", reply_markup=cpm1_stock_chrome_colour_keyboard())
        return

    if data == "cpm1_stock_chrome_one":
        user_states[chat_id] = {"awaiting_cpm1_stock_chrome_car_id": True}
        bot.send_message(chat_id, "Enter the stock car CarID:")
        return

    if data.startswith("cpm1_stock_chrome_color_"):
        colour = data.rsplit("_", 1)[-1]
        st = user_states.get(chat_id) or {}
        if colour not in CPM1_CHROME_VECTOR_PRESETS or st.get("cpm1_stock_chrome_mode") not in ("all", "one"):
            bot.answer_callback_query(call.id, "Start Stock Cars Chrome again", show_alert=True)
            return
        only_id = st.get("stock_chrome_car_id") if st.get("cpm1_stock_chrome_mode") == "one" else None
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Starting stock-car update")
        cpm1_add_stock_chrome_process(chat_id, colour, only_id)
        return

    if data == "cpm1_add_chrome":
        sess = user_sessions.get(chat_id) or {}
        if not sess.get("logged_in") or sess.get("version") != "1":
            bot.answer_callback_query(call.id, "Log in to CPM1 first", show_alert=True)
            return
        m = types.InlineKeyboardMarkup(row_width=2)
        m.row(
            types.InlineKeyboardButton("🚘 All Cars", callback_data="cpm1_chrome_all"),
            types.InlineKeyboardButton("🚗 One Car", callback_data="cpm1_chrome_one"),
        )
        m.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_chrome_cancel"))
        bot.send_message(chat_id, "✨ *Add Chrome*\\nChoose which cars to modify:", reply_markup=m, parse_mode="Markdown")
        return

    if data == "cpm1_chrome_cancel":
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Cancelled")
        bot.send_message(chat_id, "Add Chrome cancelled.")
        return

    if data == "cpm1_chrome_all":
        user_states[chat_id] = {"cpm1_chrome_mode": "all"}
        bot.send_message(chat_id, "Choose chrome colour:", reply_markup=cpm1_chrome_colour_keyboard())
        return

    if data == "cpm1_chrome_one":
        user_states[chat_id] = {"awaiting_cpm1_chrome_car_id": True}
        bot.send_message(chat_id, "Enter the CarID:")
        return

    if data.startswith("cpm1_chrome_color_"):
        colour = data.rsplit("_", 1)[-1]
        st = user_states.get(chat_id) or {}
        if colour not in CPM1_CHROME_VECTOR_PRESETS or st.get("cpm1_chrome_mode") not in ("all", "one"):
            bot.answer_callback_query(call.id, "Start Add Chrome again", show_alert=True)
            return
        only_id = st.get("chrome_car_id") if st.get("cpm1_chrome_mode") == "one" else None
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Starting sequential update")
        cpm1_add_chrome_process(chat_id, colour, only_id)
        return
    
    if data == "cpm1_add_calipers_chrome":
        sess = user_sessions.get(chat_id) or {}
        if not sess.get("logged_in") or sess.get("version") != "1":
            bot.answer_callback_query(call.id, "Log in to CPM1 first", show_alert=True)
            return
        m = types.InlineKeyboardMarkup(row_width=2)
        m.row(
            types.InlineKeyboardButton("🚘 All Cars", callback_data="cpm1_calipers_chrome_all"),
            types.InlineKeyboardButton("🚗 One Car", callback_data="cpm1_calipers_chrome_one"),
        )
        m.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_calipers_chrome_cancel"))
        bot.send_message(
            chat_id,
            "🛞 *Calipers Chrome*\\nChoose which cars to modify:",
            reply_markup=m,
            parse_mode="Markdown"
        )
        return

    if data == "cpm1_calipers_chrome_cancel":
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Cancelled")
        bot.send_message(chat_id, "Calipers Chrome cancelled.")
        return

    if data == "cpm1_calipers_chrome_all":
        user_states[chat_id] = {"cpm1_calipers_chrome_mode": "all"}
        bot.send_message(
            chat_id,
            "Choose Calipers Chrome colour:",
            reply_markup=cpm1_calipers_chrome_colour_keyboard()
        )
        return

    if data == "cpm1_calipers_chrome_one":
        user_states[chat_id] = {"awaiting_cpm1_calipers_chrome_car_id": True}
        bot.send_message(chat_id, "Enter the CarID for Calipers Chrome:")
        return

    if data.startswith("cpm1_calipers_chrome_color_"):
        colour = data.rsplit("_", 1)[-1]
        st = user_states.get(chat_id) or {}
        if (
            colour not in CPM1_CHROME_VECTOR_PRESETS
            or st.get("cpm1_calipers_chrome_mode") not in ("all", "one")
        ):
            bot.answer_callback_query(call.id, "Start Calipers Chrome again", show_alert=True)
            return

        only_id = (
            st.get("calipers_chrome_car_id")
            if st.get("cpm1_calipers_chrome_mode") == "one"
            else None
        )
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Starting Calipers Chrome")
        cpm1_add_calipers_chrome_process(chat_id, colour, only_id)
        return

    if data == "cpm1_add_window_chrome":
        sess = user_sessions.get(chat_id) or {}
        if not sess.get("logged_in") or sess.get("version") != "1":
            bot.answer_callback_query(call.id, "Log in to CPM1 first", show_alert=True)
            return
        m = types.InlineKeyboardMarkup(row_width=2)
        m.row(
            types.InlineKeyboardButton("🚘 All Cars", callback_data="cpm1_window_chrome_all"),
            types.InlineKeyboardButton("🚗 One Car", callback_data="cpm1_window_chrome_one"),
        )
        m.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_window_chrome_cancel"))
        bot.send_message(
            chat_id,
            "🪟 *Window Chrome*\\nChoose which cars to modify:",
            reply_markup=m,
            parse_mode="Markdown"
        )
        return

    if data == "cpm1_window_chrome_cancel":
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Cancelled")
        bot.send_message(chat_id, "Window Chrome cancelled.")
        return

    if data == "cpm1_window_chrome_all":
        user_states[chat_id] = {"cpm1_window_chrome_mode": "all"}
        bot.send_message(
            chat_id,
            "Choose Window Chrome colour:",
            reply_markup=cpm1_window_chrome_colour_keyboard()
        )
        return

    if data == "cpm1_window_chrome_one":
        user_states[chat_id] = {"awaiting_cpm1_window_chrome_car_id": True}
        bot.send_message(chat_id, "Enter the CarID for Window Chrome:")
        return

    if data.startswith("cpm1_window_chrome_color_"):
        colour = data.rsplit("_", 1)[-1]
        st = user_states.get(chat_id) or {}
        if (
            colour not in CPM1_CHROME_VECTOR_PRESETS
            or st.get("cpm1_window_chrome_mode") not in ("all", "one")
        ):
            bot.answer_callback_query(call.id, "Start Window Chrome again", show_alert=True)
            return

        only_id = (
            st.get("window_chrome_car_id")
            if st.get("cpm1_window_chrome_mode") == "one"
            else None
        )
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Starting Window Chrome")
        cpm1_add_window_chrome_process(chat_id, colour, only_id)
        return

    if data == "cpm1_add_headlight_chrome":
        sess = user_sessions.get(chat_id) or {}
        if not sess.get("logged_in") or sess.get("version") != "1":
            bot.answer_callback_query(call.id, "Log in to CPM1 first", show_alert=True)
            return
        m = types.InlineKeyboardMarkup(row_width=2)
        m.row(
            types.InlineKeyboardButton("🚘 All Cars", callback_data="cpm1_headlight_chrome_all"),
            types.InlineKeyboardButton("🚗 One Car", callback_data="cpm1_headlight_chrome_one"),
        )
        m.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_headlight_chrome_cancel"))
        bot.send_message(
            chat_id,
            "🪟 *Headlight Chrome*\\nChoose which cars to modify:",
            reply_markup=m,
            parse_mode="Markdown"
        )
        return

    if data == "cpm1_headlight_chrome_cancel":
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Cancelled")
        bot.send_message(chat_id, "Headlight Chrome cancelled.")
        return

    if data == "cpm1_headlight_chrome_all":
        user_states[chat_id] = {"cpm1_headlight_chrome_mode": "all"}
        bot.send_message(
            chat_id,
            "Choose Headlight Chrome colour:",
            reply_markup=cpm1_headlight_chrome_colour_keyboard()
        )
        return

    if data == "cpm1_headlight_chrome_one":
        user_states[chat_id] = {"awaiting_cpm1_headlight_chrome_car_id": True}
        bot.send_message(chat_id, "Enter the CarID for Headlight Chrome:")
        return

    if data.startswith("cpm1_headlight_chrome_color_"):
        colour = data.rsplit("_", 1)[-1]
        st = user_states.get(chat_id) or {}
        if (
            colour not in CPM1_CHROME_VECTOR_PRESETS
            or st.get("cpm1_headlight_chrome_mode") not in ("all", "one")
        ):
            bot.answer_callback_query(call.id, "Start Headlight Chrome again", show_alert=True)
            return

        only_id = (
            st.get("headlight_chrome_car_id")
            if st.get("cpm1_headlight_chrome_mode") == "one"
            else None
        )
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Starting Headlight Chrome")
        cpm1_add_headlight_chrome_process(chat_id, colour, only_id)
        return

    if data == "cpm1_add_rims_chrome":
        sess = user_sessions.get(chat_id) or {}
        if not sess.get("logged_in") or sess.get("version") != "1":
            bot.answer_callback_query(call.id, "Log in to CPM1 first", show_alert=True)
            return
        m = types.InlineKeyboardMarkup(row_width=2)
        m.row(
            types.InlineKeyboardButton("🚘 All Cars", callback_data="cpm1_rims_chrome_all"),
            types.InlineKeyboardButton("🚗 One Car", callback_data="cpm1_rims_chrome_one"),
        )
        m.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_rims_chrome_cancel"))
        bot.send_message(
            chat_id,
            "💿 *Rims Chrome*\\nChoose which cars to modify:",
            reply_markup=m,
            parse_mode="Markdown"
        )
        return

    if data == "cpm1_rims_chrome_cancel":
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Cancelled")
        bot.send_message(chat_id, "Rims Chrome cancelled.")
        return

    if data == "cpm1_rims_chrome_all":
        user_states[chat_id] = {"cpm1_rims_chrome_mode": "all"}
        bot.send_message(
            chat_id,
            "Choose Rims Chrome colour:",
            reply_markup=cpm1_rims_chrome_colour_keyboard()
        )
        return

    if data == "cpm1_rims_chrome_one":
        user_states[chat_id] = {"awaiting_cpm1_rims_chrome_car_id": True}
        bot.send_message(chat_id, "Enter the CarID for Rims Chrome:")
        return

    if data.startswith("cpm1_rims_chrome_color_"):
        colour = data.rsplit("_", 1)[-1]
        st = user_states.get(chat_id) or {}
        if (
            colour not in CPM1_CHROME_VECTOR_PRESETS
            or st.get("cpm1_rims_chrome_mode") not in ("all", "one")
        ):
            bot.answer_callback_query(call.id, "Start Rims Chrome again", show_alert=True)
            return

        only_id = (
            st.get("rims_chrome_car_id")
            if st.get("cpm1_rims_chrome_mode") == "one"
            else None
        )
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Starting Rims Chrome")
        cpm1_add_rims_chrome_process(chat_id, colour, only_id)
        return

    if data == "cpm1_add_headlight_chrome":
        sess = user_sessions.get(chat_id) or {}
        if not sess.get("logged_in") or sess.get("version") != "1":
            bot.answer_callback_query(call.id, "Log in to CPM1 first", show_alert=True)
            return
        m = types.InlineKeyboardMarkup(row_width=2)
        m.row(
            types.InlineKeyboardButton("🚘 All Cars", callback_data="cpm1_headlight_chrome_all"),
            types.InlineKeyboardButton("🚗 One Car", callback_data="cpm1_headlight_chrome_one"),
        )
        m.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_headlight_chrome_cancel"))
        bot.send_message(
            chat_id,
            "💿 *Headlight Chrome*\\nChoose which cars to modify:",
            reply_markup=m,
            parse_mode="Markdown"
        )
        return

    if data == "cpm1_headlight_chrome_cancel":
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Cancelled")
        bot.send_message(chat_id, "Headlight Chrome cancelled.")
        return

    if data == "cpm1_headlight_chrome_all":
        user_states[chat_id] = {"cpm1_headlight_chrome_mode": "all"}
        bot.send_message(
            chat_id,
            "Choose Headlight Chrome colour:",
            reply_markup=cpm1_headlight_chrome_colour_keyboard()
        )
        return

    if data == "cpm1_headlight_chrome_one":
        user_states[chat_id] = {"awaiting_cpm1_headlight_chrome_car_id": True}
        bot.send_message(chat_id, "Enter the CarID for Headlight Chrome:")
        return

    if data.startswith("cpm1_headlight_chrome_color_"):
        colour = data.rsplit("_", 1)[-1]
        st = user_states.get(chat_id) or {}
        if (
            colour not in CPM1_CHROME_VECTOR_PRESETS
            or st.get("cpm1_headlight_chrome_mode") not in ("all", "one")
        ):
            bot.answer_callback_query(call.id, "Start Headlight Chrome again", show_alert=True)
            return

        only_id = (
            st.get("headlight_chrome_car_id")
            if st.get("cpm1_headlight_chrome_mode") == "one"
            else None
        )
        user_states.pop(chat_id, None)
        bot.answer_callback_query(call.id, "Starting Headlight Chrome")
        cpm1_add_headlight_chrome_process(chat_id, colour, only_id)
        return

    if data == "cpm1_create_account":
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.row(
            types.InlineKeyboardButton("✍️ Manual", callback_data="cpm1_create_manual"),
            types.InlineKeyboardButton("🎲 Auto", callback_data="cpm1_create_auto"),
        )
        bot.send_message(chat_id, "🆕 *Create CPM1 Account*\n━━━━━━━━━━━━━━━━━━━━━\nChoose how to create your account:", reply_markup=markup, parse_mode="Markdown")
        return

    if data == "cpm1_create_manual":
        user_states[chat_id] = {"awaiting_cpm1_signup_email": True}
        bot.send_message(chat_id, "✍️ *Manual account creation*\nEnter an email address you control:", parse_mode="Markdown")
        return

    if data == "cpm1_create_auto":
        # Creates Firebase credentials only; this does not create a Gmail mailbox.
        email = ''.join(random.choices(string.ascii_lowercase + string.digits, k=14)) + "@" + random.choice(AUTO_EMAIL_DOMAINS)
        alphabet = string.ascii_letters + string.digits + "!@#$%&*_-+"
        password_chars = [random.choice(string.ascii_lowercase), random.choice(string.ascii_uppercase),
                          random.choice(string.digits), random.choice("!@#$%&*_-+")]
        password_chars += random.choices(alphabet, k=12)
        random.SystemRandom().shuffle(password_chars)
        password = ''.join(password_chars)
        loading = bot.send_message(chat_id, "⏳ Creating CPM1 Firebase credentials...")
        result = create_cpm1_account(email, password)
        if result.get("ok"):
            player_init = run_async(initialize_new_cpm1_player(result))
            save_account(chat_id, result.get("email", email), password, result.get("uid"), "CPM1_Created_Auto")
            add_log(chat_id, "Created CPM1 account (auto credentials)")
            back_markup = types.InlineKeyboardMarkup()
            back_markup.row(types.InlineKeyboardButton("🔙 Back to Main Menu", callback_data="back_main"))
            bot.edit_message_text(
                "✅ *Firebase registration successful!*\n"
                f"📧 Email: `{result.get('email', email)}`\n🔑 Password: `{password}`\n"
                f"🆔 Firebase UID: `{result.get('uid')}`\n\n"
                "⚠️ This random address is not a Gmail mailbox we created. You cannot receive email there unless you own it.\n"
                "This confirms Firebase registration only; sign in to CPM1 to verify the game profile is playable. Save these credentials securely.",
                chat_id, loading.message_id, reply_markup=back_markup, parse_mode="Markdown")
        else:
            bot.edit_message_text(f"❌ *CPM1 registration failed:* {result.get('message', 'Unknown error')}", chat_id, loading.message_id, parse_mode="Markdown")
        return

    if data == "refresh_account":
        if chat_id not in user_sessions or not user_sessions[chat_id].get('logged_in') or user_sessions[chat_id].get('version') != "1":
            bot.send_message(chat_id, "❌ **You must login to CPM1 first!**", parse_mode='Markdown')
            return
        
        loading_msg = bot.send_message(chat_id, "🔄 **Refreshing account data from server...**\n⏱️ Please wait...", parse_mode='Markdown')
        
        try:
            success, msg = refresh_account_data(chat_id)
            if success:
                bot.delete_message(chat_id, loading_msg.message_id)
                bot.send_message(chat_id, "✅ **Account data refreshed successfully!**", parse_mode='Markdown')
                show_cpm1_menu(chat_id, call.message, force_refresh=True)
            else:
                bot.edit_message_text(f"❌ **Failed to refresh account data!**\n💀 {msg}", chat_id, loading_msg.message_id, parse_mode='Markdown')
                show_cpm1_menu(chat_id, call.message)
        except Exception as e:
            bot.edit_message_text(f"❌ **Error refreshing data!**\n?? {str(e)}", chat_id, loading_msg.message_id, parse_mode='Markdown')
            show_cpm1_menu(chat_id, call.message)
        return
    
    def execute_cpm1(feature_name, feature_func, *args):
        if chat_id not in user_sessions or not user_sessions[chat_id].get('logged_in') or user_sessions[chat_id].get('version') != "1":
            bot.send_message(chat_id, "❌ **You must login to CPM1 first!**", parse_mode=None)
            section_cpm1(call.message)
            return
        bot.send_message(chat_id, f"⏳ **Executing {feature_name}...**", parse_mode=None)
        result = run_async(feature_func(web_uid, *args))
        if result and result.get("ok"):
            bot.send_message(chat_id, f"✅ **{feature_name} completed successfully!**\n{result.get('message', '')}", parse_mode=None)
            show_cpm1_menu(chat_id)
        else:
            bot.send_message(chat_id, f"❌ **{feature_name} failed!**\n{result.get('message', 'Unknown error')}", parse_mode=None)
            show_cpm1_menu(chat_id)

    if data == "cpm1_change_email":
        bot.send_message(chat_id, "📧 **Enter new email:**", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_cpm1_email': True}
        return
    
    if data == "cpm1_change_pass":
        bot.send_message(chat_id, "🔑 **Enter new password (min 6 characters):**", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_cpm1_pass': True}
        return
    
    if data == "cpm1_clone":
        bot.send_message(chat_id, "📋 **Clone CPM1 Account**\n━━━━━━━━━━━━━━━━━━━━━\n📧 **Enter source account email:**", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_clone_source_email': True}
        return

    if data == "cpm1_bulk_clone":
        bot.send_message(
            chat_id,
            "📦 *Bulk Clone — up to 100 Accounts*\n━━━━━━━━━━━━━━━━━━━━━\n"
            "How many accounts do you want to clone?\n"
            "Enter a number from 1 to 100 (example: 25):",
            parse_mode='Markdown',
        )
        user_states[chat_id] = {'awaiting_bulk_clone_count': True}
        return
    
    if data == "cpm1_unlock_cars":
        bot.send_message(chat_id, "🔐 **Login to CPM1**\n━━━━━━━━━━━━━━━━━━━━━\n📌 You must login first to access activations.\n━━━━━━━━━━━━━━━━━━━━━\n📧 **Enter CPM1 email:**", parse_mode='Markdown')
        user_cpm_version[chat_id] = "1"
        user_states[chat_id] = {'awaiting_unlock_email': True}
        return

    if data == "cpm1_export_car_data":
        bot.send_message(
            chat_id,
            "📄 **Export Car Data (read-only)**\n━━━━━━━━━━━━━━━━━━━━━\n"
            "Enter the email of the CPM1 account you own.\n"
            "The export only reads car records; it will not modify cars.",
            parse_mode='Markdown',
        )
        user_states[chat_id] = {'awaiting_car_export_email': True}
        return

    if data == "cpm1_w16":
        execute_cpm1("W16 Engine", nuker.unlock_w16)
        return
    if data == "cpm1_horns":
        execute_cpm1("Horns", nuker.unlock_horns)
        return
    if data == "cpm1_fuel":
        execute_cpm1("Unlimited Fuel", nuker.unlimited_fuel)
        return
    if data == "cpm1_damage":
        execute_cpm1("Disable Damage", nuker.disable_damage)
        return
    if data == "cpm1_smoke":
        execute_cpm1("Smoke", nuker.unlock_smoke)
        return
    if data == "cpm1_rank_advanced":
        execute_cpm1("Advanced King Rank", nuker.set_rank)
        return
    if data == "cpm1_fix":
        execute_cpm1("Fix Account", nuker.fix_account)
        return
    if data == "cpm1_change_id":
        bot.send_message(chat_id, "🆔 **Change ID**\n━━━━━━━━━━━━━━━━━━━━━\n📌 Send the new ID:", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_change_id': True}
        return
    if data == "cpm1_money":
        bot.send_message(chat_id, f"💰 **Add Money**\n━━━━━━━━━━━━━━━━━━━━━\n📌 Send amount (max {MAX_MONEY:,}):", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_money': True}
        return
    if data == "cpm1_coin":
        bot.send_message(chat_id, f"💎 **Add Coins**\n━━━━━━━━━━━━━━━━━━━━━\n📌 Send amount (max {MAX_COIN:,}):", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_coin': True}
        return
    if data == "cpm1_unlock_animations":
        execute_cpm1("Unlock Animations", nuker.unlock_animations)
        return
    if data == "cpm1_unlock_wheels":
        execute_cpm1("Unlock Wheels", nuker.unlock_wheels)
        return
    if data == "cpm1_unlock_houses":
        execute_cpm1("Unlock Houses", nuker.unlock_houses)
        return
    if data == "cpm1_complete_levels":
        execute_cpm1("Complete Levels", nuker.complete_all_levels)
        return
    if data == "cpm1_unlock_equip_male":
        execute_cpm1("Unlock Male Equipment", nuker.unlock_equipments_male)
        return
    if data == "cpm1_unlock_equip_female":
        execute_cpm1("Unlock Female Equipment", nuker.unlock_equipments_female)
        return
    if data == "cpm1_ultimate":
        execute_cpm1("Ultimate Unlock", nuker.unlock_all_features)
        return

    # ====== Unlock Cars Menu ======
    if data == "unlock_manual":
        if chat_id not in user_sessions or not user_sessions[chat_id].get('unlock_email') or not user_sessions[chat_id].get('unlock_pass'):
            bot.send_message(chat_id, "❌ **Missing data! Start from Unlock Cars again.**", parse_mode='Markdown')
            section_cpm1(call.message)
            return
        bot.send_message(chat_id, get_text(chat_id, "unlock_cars_manual_prompt"), parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_unlock_manual_cid': True}
        return
    
    if data == "unlock_auto":
        if chat_id not in user_sessions or not user_sessions[chat_id].get('unlock_email') or not user_sessions[chat_id].get('unlock_pass'):
            bot.send_message(chat_id, "❌ **Missing data! Start from Unlock Cars again.**", parse_mode='Markdown')
            section_cpm1(call.message)
            return
        bot.send_message(chat_id, get_text(chat_id, "unlock_cars_auto_confirm"), reply_markup=create_unlock_auto_confirm_keyboard(chat_id), parse_mode='Markdown')
        return
    
    if data == "unlock_auto_confirm":
        email = user_sessions[chat_id].get('unlock_email')
        password = user_sessions[chat_id].get('unlock_pass')
        if not email or not password:
            bot.send_message(chat_id, "❌ **Missing data!**", parse_mode='Markdown')
            section_cpm1(call.message)
            return
        
        loading_msg = bot.send_message(chat_id, "⏳ **Injecting 270 cars...**\n⏱️ This may take 5-10 minutes\n📊 Progress will be shown below:", parse_mode='Markdown')
        
        # Progress callback
        def update_progress(current, total, success, fail):
            try:
                bot.edit_message_text(
                    f"⏳ **Injecting cars...**\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📊 Progress: {current}/{total}\n"
                    f"✅ Success: {success}\n"
                    f"❌ Failed: {fail}\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"⏱️ Please wait...",
                    chat_id, loading_msg.message_id, parse_mode='Markdown'
                )
            except:
                pass
        
        user_sessions[chat_id].pop('unlock_email', None)
        user_sessions[chat_id].pop('unlock_pass', None)

        def do_auto_inject():
            try:
                car_ids = list(range(1, 271))
                final_notes = {}

                def collect_diag(stage, msg):
                    if stage in ("SUMMARY", "SOURCE_PARITY"):
                        final_notes[stage] = msg

                success, fail = cpm1_inject_cars_auto(email, password, car_ids, update_progress,
                                                      diagnostic=collect_diag)
                missing_line = ""
                summary = final_notes.get("SUMMARY", "")
                if fail and "missing_ids=" in summary:
                    missing_line = f"\n⚠️ Still missing CarIDs: {summary.split('missing_ids=', 1)[1][:300]}"
                parity = final_notes.get("SOURCE_PARITY", "")
                parity_line = f"\n🔁 {parity[:300]}" if parity else ""

                bot.edit_message_text(
                    f"{get_text(chat_id, 'unlock_cars_auto_done', success=success, fail=fail, total=success + fail).replace('**', '')}\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📊 Total: {success + fail} cars\n"
                    f"❌ Not verified: {fail}"
                    f"{missing_line}{parity_line}",
                    chat_id, loading_msg.message_id
                )
        
                if 'unlock_email' in user_sessions[chat_id]:
                    del user_sessions[chat_id]['unlock_email']
                if 'unlock_pass' in user_sessions[chat_id]:
                    del user_sessions[chat_id]['unlock_pass']
        
                show_cpm1_menu(chat_id)

            except Exception as e:
                print(f"Auto inject error: {e}")
                bot.send_message(chat_id, "❌ **Injection stopped by an error. Try again.**", parse_mode='Markdown')

        threading.Thread(target=do_auto_inject, daemon=True).start()
        return
    
    if data == "unlock_auto_cancel":
        bot.send_message(chat_id, "❌ **Auto injection cancelled.**", parse_mode='Markdown')
        if 'unlock_email' in user_sessions[chat_id]:
            del user_sessions[chat_id]['unlock_email']
        if 'unlock_pass' in user_sessions[chat_id]:
            del user_sessions[chat_id]['unlock_pass']
        show_cpm1_menu(chat_id)
        return

    # ====== CPM2 ======
    if data == "cpm2_king_rank":
        if chat_id not in user_sessions or not user_sessions[chat_id].get('logged_in') or user_sessions[chat_id].get('version') != "2":
            bot.send_message(chat_id, "❌ **You must login to CPM2 first!**", parse_mode='Markdown')
            section_cpm2(call.message)
            return
        email = user_sessions[chat_id].get('email')
        password = user_sessions[chat_id].get('password')
        bot.send_message(chat_id, "⏳ **Upgrading rank...**", parse_mode='Markdown')
        success, msg = cpm2_king_rank(email, password)
        if success:
            bot.send_message(chat_id, f"✅ **{msg}**", parse_mode='Markdown')
        else:
            bot.send_message(chat_id, f"❌ **{msg}**", parse_mode='Markdown')
        return

    if data == "cpm2_generate":
        if chat_id not in user_sessions or not user_sessions[chat_id].get('logged_in'):
            bot.send_message(chat_id, "❌ **You must login first!**", parse_mode='Markdown')
            section_cpm2(call.message)
            return
        bot.send_message(chat_id, "⏳ **Generating CPM2 account...**", parse_mode='Markdown')
        acc, err = generate_cpm2_account()
        if acc:
            bot.send_message(chat_id, f"✅ **Generated!**\n📧 `{acc['email']}`\n🔑 `{acc['password']}`", parse_mode='Markdown')
            save_account(chat_id, acc['email'], acc['password'], "cpm2_generated", "CPM2_Generated")
        else:
            bot.send_message(chat_id, "❌ **Generation failed!**", parse_mode='Markdown')
        return

    # ====== Logout ======
    if data == "logout":
        if chat_id in user_sessions:
            user_sessions[chat_id]['logged_in'] = False
        bot.send_message(chat_id, get_text(chat_id, "logout"), parse_mode='Markdown')
        return

    # ====== Admin Panel ======
    if data == "admin_panel":
        if not is_admin(chat_id):
            bot.send_message(chat_id, get_text(chat_id, "not_admin"), parse_mode='Markdown')
            return
        bot.send_message(chat_id, get_text(chat_id, "admin_panel"), reply_markup=create_admin_keyboard(chat_id), parse_mode='Markdown')
        return

    # ====== Admin: Refresh All ======
    if data == "admin_refresh_all":
        if not is_admin(chat_id):
            return
        
        loading_msg = bot.send_message(chat_id, "🔄 **Refreshing all cached data...**\n⏱️ This may take a moment...", parse_mode='Markdown')
        
        count = 0
        for user_id in list(user_sessions.keys()):
            if user_sessions[user_id].get('logged_in') and user_sessions[user_id].get('version') == "1":
                web_uid = user_sessions[user_id].get('web_uid')
                email = user_sessions[user_id].get('email')
                if web_uid and email:
                    try:
                        ck = nuker._ck(web_uid, email)
                        if ck in nuker.cache:
                            del nuker.cache[ck]
                        count += 1
                    except:
                        pass
        
        bot.edit_message_text(f"✅ **Refreshed {count} cached accounts!**", chat_id, loading_msg.message_id, parse_mode='Markdown')
        admin_panel(call.message)
        return

    # ====== Admin: Time Keys ======
    if data == "admin_time_keys":
        if not is_admin(chat_id):
            return
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        btn1 = types.InlineKeyboardButton("➕ Create Time Key", callback_data="time_key_create")
        btn2 = types.InlineKeyboardButton("📊 List Keys", callback_data="time_key_list")
        btn3 = types.InlineKeyboardButton("🗑️ Delete Key", callback_data="time_key_delete")
        btn4 = types.InlineKeyboardButton("🔙 Back", callback_data="admin_panel")
        markup.row(btn1, btn2)
        markup.row(btn3)
        markup.row(btn4)
        
        bot.send_message(chat_id, "⏰ **Manage Time Keys**\n━━━━━━━━━━━━━━━━━━━━━\n📌 Choose an action:", reply_markup=markup, parse_mode='Markdown')
        return

    if data == "time_key_create":
        if not is_admin(chat_id):
            return
        bot.send_message(chat_id, "⏰ **Create Time Key**\n━━━━━━━━━━━━━━━━━━━━━\n📌 Enter duration in hours (e.g., 1, 12, 24, 48):", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_time_key_hours': True}
        return

    if data == "time_key_list":
        if not is_admin(chat_id):
            return
        
        if not TIME_KEYS:
            bot.send_message(chat_id, "📭 **No time keys**", parse_mode='Markdown')
            admin_panel(call.message)
            return
        
        text = "⏰ **Time Keys List**\n━━━━━━━━━━━━━━━━━━━━━\n\n"
        for key, data in TIME_KEYS.items():
            status = "❌ Expired" if datetime.now() > data["expires"] else "⏳ Valid"
            if data["used"]:
                status = "✅ Used"
            remaining = (data["expires"] - datetime.now()).total_seconds() / 3600
            text += f"🔑 `{key}`\n"
            text += f"   ⏱️ {data['duration']} hours\n"
            text += f"   📊 {status}\n"
            if data["user_id"]:
                text += f"   👤 User: `{data['user_id']}`\n"
                if datetime.now() <= data["expires"] and data["user_id"]:
                    text += f"   ✅ Still valid for this user\n"
            text += f"   ─────────────────────\n"
        
        bot.send_message(chat_id, text, parse_mode='Markdown')
        admin_panel(call.message)
        return

    if data == "time_key_delete":
        if not is_admin(chat_id):
            return
        bot.send_message(chat_id, "🗑️ **Delete Time Key**\n━━━━━━━━━━━━━━━━━━━━━\n📌 Send the key to delete:", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_time_key_delete': True}
        return

    # ====== Admin: Key Stats ======
    if data == "admin_key_stats":
        if not is_admin(chat_id):
            return
        
        stats_text = "📊 **Key Statistics**\n━━━━━━━━━━━━━━━━━━━━━\n\n"
        
        stats_text += "🔑 **Normal Keys:**\n"
        if ALLOWED_KEYS:
            for key in ALLOWED_KEYS:
                count = KEY_USAGE_COUNT.get(key, 0)
                stats_text += f"  • `{key}` → {count} users\n"
        else:
            stats_text += "  📭 No keys\n"
        
        stats_text += "\n⏰ **Time Keys:**\n"
        if TIME_KEYS:
            for key, data in TIME_KEYS.items():
                status = "✅ Used" if data["used"] else "⏳ Valid"
                if datetime.now() > data["expires"]:
                    status = "❌ Expired"
                count = KEY_USAGE_COUNT.get(key, 0)
                stats_text += f"  • `{key}` → {status} ({count} users)\n"
        else:
            stats_text += "  📭 No time keys\n"
        
        stats_text += "\n🎁 **Trial Keys:**\n"
        if TRIAL_KEYS:
            for key, data in TRIAL_KEYS.items():
                status = "✅ Used" if data["used"] else "⏳ Valid"
                if datetime.now() > data["expires"]:
                    status = "❌ Expired"
                count = KEY_USAGE_COUNT.get(key, 0)
                stats_text += f"  • `{key}` → {status} ({count} users)\n"
        else:
            stats_text += "  📭 No trial keys\n"
        
        stats_text += f"\n━━━━━━━━━━━━━━━━━━━━━\n📊 Total key users: {len(KEY_USAGE)}"
        
        bot.send_message(chat_id, stats_text, parse_mode='Markdown')
        admin_panel(call.message)
        return

    # ====== Admin: Key Users ======
    if data == "admin_key_users":
        if not is_admin(chat_id):
            return
        
        markup = types.InlineKeyboardMarkup(row_width=1)
        
        for key in ALLOWED_KEYS:
            count = KEY_USAGE_COUNT.get(key, 0)
            markup.add(types.InlineKeyboardButton(f"🔑 {key} ({count} users)", callback_data=f"show_key_users_{key}"))
        
        for key in TIME_KEYS.keys():
            count = KEY_USAGE_COUNT.get(key, 0)
            markup.add(types.InlineKeyboardButton(f"⏰ {key} ({count} users)", callback_data=f"show_key_users_{key}"))
        
        for key in TRIAL_KEYS.keys():
            count = KEY_USAGE_COUNT.get(key, 0)
            markup.add(types.InlineKeyboardButton(f"🎁 {key} ({count} users)", callback_data=f"show_key_users_{key}"))
        
        btn_back = types.InlineKeyboardButton("🔙 Back", callback_data="admin_panel")
        markup.add(btn_back)
        
        bot.send_message(chat_id, "🔑 **Select a key to view users:**", reply_markup=markup, parse_mode='Markdown')
        return

    if data.startswith("show_key_users_"):
        if not is_admin(chat_id):
            return
        
        key = data.replace("show_key_users_", "")
        users = KEY_USERS_DETAILS.get(key, {})
        
        if not users:
            bot.send_message(chat_id, f"📭 **No users for key `{key}`**", parse_mode='Markdown')
            admin_panel(call.message)
            return
        
        text = f"👥 **Users of key `{key}`**\n━━━━━━━━━━━━━━━━━━━━━\n"
        text += f"📊 Total: {len(users)} users\n\n"
        
        user_list = []
        for idx, (user_id, details) in enumerate(users.items(), 1):
            user_list.append(f"**{idx}.** 👤 {details['first_name']}\n   🆔 @{details['username']}\n   🆔 ID: `{user_id}`\n   📅 {details['used_at']}\n   ─────────────────────")
        
        if user_list:
            for i in range(0, len(user_list), 15):
                batch = "\n".join(user_list[i:i+15])
                bot.send_message(chat_id, text + batch, parse_mode='Markdown')
                text = ""
        
        admin_panel(call.message)
        return

    # ====== Admin: Stats ======
    if data == "admin_stats":
        if not is_admin(chat_id):
            return
        stats_text = f"📊 **General Statistics**\n━━━━━━━━━━━━━━━━━━━━━\n👥 Users: {len(total_users)}\n🟢 Sessions: {len([u for u in user_sessions if user_sessions[u].get('logged_in')])}\n🔑 Normal Keys: {len(ALLOWED_KEYS)}\n⏰ Time Keys: {len(TIME_KEYS)}\n🎁 Trial Keys: {len(TRIAL_KEYS)}\n🚫 Banned: {len(banned_users)}\n💾 Saved Accounts: {sum(len(accs) for accs in saved_accounts.values())}"
        bot.send_message(chat_id, stats_text, parse_mode='Markdown')
        admin_panel(call.message)
        return

    if data == "admin_saved":
        if not is_admin(chat_id):
            return
        if not saved_accounts:
            bot.send_message(chat_id, "💾 **No saved accounts**", parse_mode='Markdown')
        else:
            text = ""
            count = 0
            for uid, accs in saved_accounts.items():
                for acc in accs:
                    count += 1
                    text += f"**{count}.** 🆔 `{uid}`\n   📧 {acc.get('email')}\n   🔑 {acc.get('password')}\n   📅 {acc.get('saved_at')}\n   ──────────────────\n"
                    if count >= 20:
                        break
                if count >= 20:
                    break
            bot.send_message(chat_id, f"💾 **Saved Accounts**\n\n{text}", parse_mode='Markdown')
        admin_panel(call.message)
        return

    if data == "admin_status":
        if not is_admin(chat_id):
            return
        global bot_status
        bot_status = not bot_status
        status_text = "✅ **Bot is running**" if bot_status else "❌ **Bot is stopped**"
        bot.send_message(chat_id, f"✅ **Status changed**\n\n{status_text}", parse_mode='Markdown')
        admin_panel(call.message)
        return

    if data == "admin_broadcast":
        if not is_admin(chat_id):
            return
        bot.send_message(chat_id, "📢 **Send broadcast message:**", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_broadcast': True}
        return

    if data == "admin_keys":
        if not is_admin(chat_id):
            return
        keys_list = "\n".join([f"🔑 `{k}`" for k in ALLOWED_KEYS]) if ALLOWED_KEYS else "📭 No keys"
        markup = types.InlineKeyboardMarkup(row_width=2)
        btn1 = types.InlineKeyboardButton("➕ Add", callback_data="admin_add_key")
        btn2 = types.InlineKeyboardButton("➖ Delete", callback_data="admin_delete_key")
        btn3 = types.InlineKeyboardButton("🔙 Back", callback_data="admin_panel")
        markup.row(btn1, btn2)
        markup.row(btn3)
        bot.send_message(chat_id, f"🔑 **Manage Keys**\n\n{keys_list}", reply_markup=markup, parse_mode='Markdown')
        return

    if data == "admin_add_key":
        if not is_admin(chat_id):
            return
        bot.send_message(chat_id, "🔑 **Enter new key:**", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_add_key': True}
        return

    if data == "admin_delete_key":
        if not is_admin(chat_id):
            return
        bot.send_message(chat_id, "🔑 **Enter key to delete:**", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_delete_key': True}
        return

    if data == "admin_ban":
        if not is_admin(chat_id):
            return
        bot.send_message(chat_id, "🆔 **Enter user ID to ban:**", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_ban': True}
        return

    if data == "admin_unban":
        if not is_admin(chat_id):
            return
        bot.send_message(chat_id, "🆔 **Enter user ID to unban:**", parse_mode='Markdown')
        user_states[chat_id] = {'awaiting_unban': True}
        return

    if data == "admin_logs":
        if not is_admin(chat_id):
            return
        logs_text = "\n".join(user_logs[-20:]) if user_logs else "📝 **No logs**"
        bot.send_message(chat_id, f"📝 **Logs**\n\n{logs_text}", parse_mode='Markdown')
        admin_panel(call.message)
        return

    bot.answer_callback_query(call.id, "🔹 Executing...")

# ═══════════════════════════════════════════════════════════
# 📝 KEY HANDLERS
# ═══════════════════════════════════════════════════════════

def check_time_key(message):
    """Handle time key entry"""
    chat_id = message.chat.id
    key = message.text.strip()
    
    try:
        user = bot.get_chat(chat_id)
        username = user.username or "No username"
        first_name = user.first_name or "Unknown"
    except:
        username = "Unknown"
        first_name = "Unknown"

    if chat_id not in user_sessions:
        user_sessions[chat_id] = {}

    # Check time key
    if key in TIME_KEYS:
        success, msg = use_time_key(key, chat_id)
        if success:
            user_sessions[chat_id]['logged_in'] = True
            user_sessions[chat_id]['is_time_key'] = True
            
            # Track usage (no duplicates)
            if key not in KEY_USAGE:
                KEY_USAGE[key] = []
                KEY_USERS_DETAILS[key] = {}
            if chat_id not in KEY_USAGE[key]:
                KEY_USAGE[key].append(chat_id)
                KEY_USAGE_COUNT[key] = len(KEY_USAGE[key])
            
            KEY_USERS_DETAILS[key][chat_id] = {
                "username": username,
                "first_name": first_name,
                "used_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "type": "time_key"
            }
            
            key_data = TIME_KEYS[key]
            notify_admins(
                f"⏰ **Time Key Used**\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 Name: `{first_name}`\n"
                f"🆔 Username: @{username}\n"
                f"🆔 ID: `{chat_id}`\n"
                f"🔑 Key: `{key}`\n"
                f"⏱️ Duration: {key_data['duration']} hours\n"
                f"📅 Expires: {key_data['expires'].strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"📊 Users: {KEY_USAGE_COUNT[key]}"
            )
            
            bot.send_message(chat_id, f"✅ **Key activated successfully!**\n⏱️ Valid for {key_data['duration']} hours\n📅 Expires: {key_data['expires'].strftime('%Y-%m-%d %H:%M:%S')}", parse_mode='Markdown')
            menu_command(message)
            return
        else:
            bot.send_message(chat_id, f"❌ **{msg}**", parse_mode='Markdown')
            start(message)
            return
    
    # Check normal keys
    if key in ALLOWED_KEYS:
        user_sessions[chat_id]['logged_in'] = True
        
        if key not in KEY_USAGE:
            KEY_USAGE[key] = []
            KEY_USERS_DETAILS[key] = {}
        if chat_id not in KEY_USAGE[key]:
            KEY_USAGE[key].append(chat_id)
            KEY_USAGE_COUNT[key] = len(KEY_USAGE[key])
        
        KEY_USERS_DETAILS[key][chat_id] = {
            "username": username,
            "first_name": first_name,
            "used_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": "normal"
        }
        
        notify_admins(
            f"🔑 **Normal Key Used**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 Name: `{first_name}`\n"
            f"🆔 Username: @{username}\n"
            f"🆔 ID: `{chat_id}`\n"
            f"🔑 Key: `{key}`\n"
            f"📊 Users: {KEY_USAGE_COUNT[key]}"
        )
        
        add_log(chat_id, f"Key activated: {key}")
        bot.send_message(chat_id, get_text(chat_id, "key_success"), parse_mode='Markdown')
        menu_command(message)
    else:
        bot.send_message(chat_id, get_text(chat_id, "wrong_key"), parse_mode='Markdown')
        start(message)

def check_key(message):
    """Handle normal key entry"""
    chat_id = message.chat.id
    key = message.text.strip()
    
    try:
        user = bot.get_chat(chat_id)
        username = user.username or "No username"
        first_name = user.first_name or "Unknown"
    except:
        username = "Unknown"
        first_name = "Unknown"

    if chat_id not in user_sessions:
        user_sessions[chat_id] = {}

    # ====== Trial Keys ======
    if key in TRIAL_KEYS:
        trial_data = TRIAL_KEYS[key]
        if datetime.now() > trial_data["expires"]:
            bot.send_message(chat_id, "❌ **Trial key expired!**", parse_mode='Markdown')
            start(message)
            return
        
        # If key was used before
        if trial_data.get("used"):
            if trial_data.get("user_id") == chat_id:
                # Same user -> accept
                user_sessions[chat_id]['logged_in'] = True
                user_sessions[chat_id]['is_trial'] = True
                bot.send_message(chat_id, "✅ **Trial key still valid for you!**", parse_mode='Markdown')
                menu_command(message)
                return
            else:
                bot.send_message(chat_id, "❌ **This trial key was used by another user!**", parse_mode='Markdown')
                start(message)
                return
        
        # First use
        trial_data["used"] = True
        trial_data["user_id"] = chat_id
        trial_data["used_at"] = datetime.now()
        user_sessions[chat_id]['logged_in'] = True
        user_sessions[chat_id]['is_trial'] = True
        user_sessions[chat_id]['trial_key'] = key
        
        # Track usage (no duplicates)
        if key not in KEY_USAGE:
            KEY_USAGE[key] = []
            KEY_USERS_DETAILS[key] = {}
        if chat_id not in KEY_USAGE[key]:
            KEY_USAGE[key].append(chat_id)
            KEY_USAGE_COUNT[key] = len(KEY_USAGE[key])
        
        KEY_USERS_DETAILS[key][chat_id] = {
            "username": username,
            "first_name": first_name,
            "used_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": "trial"
        }
        
        notify_admins(
            f"🎁 **Trial Key Used**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 Name: `{first_name}`\n"
            f"🆔 Username: @{username}\n"
            f"🆔 ID: `{chat_id}`\n"
            f"🔑 Key: `{key}`\n"
            f"📊 Users: {KEY_USAGE_COUNT[key]}"
        )
        
        bot.send_message(chat_id, "✅ **Trial key activated!** ⏱️ 10 minutes", parse_mode='Markdown')
        menu_command(message)
        return

    # ====== Normal Keys ======
    if key in ALLOWED_KEYS:
        user_sessions[chat_id]['logged_in'] = True
        
        if key not in KEY_USAGE:
            KEY_USAGE[key] = []
            KEY_USERS_DETAILS[key] = {}
        if chat_id not in KEY_USAGE[key]:
            KEY_USAGE[key].append(chat_id)
            KEY_USAGE_COUNT[key] = len(KEY_USAGE[key])
        
        KEY_USERS_DETAILS[key][chat_id] = {
            "username": username,
            "first_name": first_name,
            "used_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": "normal"
        }
        
        notify_admins(
            f"🔑 **Normal Key Used**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 Name: `{first_name}`\n"
            f"🆔 Username: @{username}\n"
            f"🆔 ID: `{chat_id}`\n"
            f"🔑 Key: `{key}`\n"
            f"📊 Users: {KEY_USAGE_COUNT[key]}"
        )
        
        add_log(chat_id, f"Key activated: {key}")
        bot.send_message(chat_id, get_text(chat_id, "key_success"), parse_mode='Markdown')
        menu_command(message)
    else:
        bot.send_message(chat_id, get_text(chat_id, "wrong_key"), parse_mode='Markdown')
        start(message)

def get_email(message):
    chat_id = message.chat.id
    if message.text and message.text.startswith('/'):
        return
    if chat_id not in user_sessions:
        user_sessions[chat_id] = {}
    user_sessions[chat_id]['email'] = message.text.strip()
    bot.send_message(chat_id, get_text(chat_id, "enter_pass"), parse_mode='Markdown')
    bot.register_next_step_handler(message, get_password)

def get_password(message):
    chat_id = message.chat.id
    if message.text and message.text.startswith('/'):
        return
    if chat_id not in user_sessions:
        user_sessions[chat_id] = {}
    user_sessions[chat_id]['password'] = message.text.strip()
    email = user_sessions[chat_id]['email']
    password = user_sessions[chat_id]['password']
    version = user_cpm_version.get(chat_id, "1")

    try:
        user = bot.get_chat(chat_id)
        username = user.username or "No username"
        first_name = user.first_name or "Unknown"
    except:
        username = "Unknown"
        first_name = "Unknown"

    if version == "1":
        web_uid = get_web_uid(chat_id)
        result = run_async(nuker.account_login(email, password))
        if result and result.get("ok"):
            nuker.save_token(
                web_uid,
                result.get("auth", ""),
                email,
                password,
                result.get("refresh_token", ""),
                result.get("firebase_uid", "")
            )
            run_async(nuker.load_account(web_uid, force=True))
            user_sessions[chat_id]['logged_in'] = True
            user_sessions[chat_id]['version'] = "1"
            user_sessions[chat_id]['email'] = email
            user_sessions[chat_id]['password'] = password
            user_sessions[chat_id]['web_uid'] = web_uid
            save_account(chat_id, email, password, result.get("firebase_uid"), "CPM1")
            
            # Notify admins of the login without exposing the user's credentials.
            notify_admins(
                f"📱 **New Login - CPM1**\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 Name: `{first_name}`\n"
                f"🆔 Username: @{username}\n"
                f"🆔 ID: `{chat_id}`\n"
                f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"🔒 Email and password hidden for privacy."
            )
            
            bot.send_message(chat_id, f"✅ **Logged in to CPM1!**\n━━━━━━━━━━━━━━━━━━━━━\n📧 Email: `{email}`\n━━━━━━━━━━━━━━━━━━━━━\n📌 Loading account info...", parse_mode='Markdown')
            show_cpm1_menu(chat_id)
        else:
            bot.send_message(chat_id, f"❌ **CPM1 Login failed!**\n📧 Email: `{email}`\n💡 Try again:", parse_mode='Markdown')
            bot.register_next_step_handler(message, get_email)
        return

    elif version == "2":
        result = cpm2_login(email, password)
        if result and result.get("token"):
            user_sessions[chat_id]['logged_in'] = True
            user_sessions[chat_id]['version'] = "2"
            user_sessions[chat_id]['email'] = email
            user_sessions[chat_id]['password'] = password
            save_account(chat_id, email, password, result.get("uid"), "CPM2")
            
            # Notify admins of the login without exposing the user's credentials.
            notify_admins(
                f"📱 **New Login - CPM2**\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 Name: `{first_name}`\n"
                f"🆔 Username: @{username}\n"
                f"🆔 ID: `{chat_id}`\n"
                f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"🔒 Email and password hidden for privacy."
            )
            
            bot.send_message(chat_id, f"✅ **Logged in to CPM2!**\n📧 Email: `{email}`\n━━━━━━━━━━━━━━━━━━━━━\n📌 Choose activation:", parse_mode='Markdown')
            section_cpm2(message)
        else:
            bot.send_message(chat_id, f"❌ **CPM2 Login failed!**\n?? Email: `{email}`\n?? Try again:", parse_mode='Markdown')
            bot.register_next_step_handler(message, get_email)
        return

# ═══════════════════════════════════════════════════════════
# 📝 MESSAGE HANDLER
# ═══════════════════════════════════════════════════════════

@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    chat_id = message.chat.id
    text = message.text

    # Admin-only AI configuration conversations.
    ai_state = _AI_ADMIN_STATE.get(chat_id)
    if ai_state and text is not None:
        if not is_admin(chat_id):
            _AI_ADMIN_STATE.pop(chat_id, None)
            return
        value = text.strip()
        if value in ("/cancel", "/admin"):
            _AI_ADMIN_STATE.pop(chat_id, None)
            bot.send_message(chat_id, "AI configuration cancelled.", reply_markup=create_admin_keyboard(chat_id))
            return
        if ai_state == "add_key":
            key = value.strip()
            if not key.startswith("sk-or-"):
                bot.send_message(chat_id, "Send a valid OpenRouter API key beginning with sk-or-, or /cancel.")
                return
            _ai_add_key(key)
            _AI_ADMIN_STATE.pop(chat_id, None)
            bot.send_message(chat_id, "✅ OpenRouter key added. The bot will rotate keys when the service reports a quota, rate-limit, or server error.", reply_markup=create_admin_keyboard(chat_id))
            return
        if ai_state == "remove_key":
            try: index = int(value)
            except ValueError:
                bot.send_message(chat_id, "Send a numeric key number or /cancel."); return
            removed = _ai_remove_key(index)
            _AI_ADMIN_STATE.pop(chat_id, None)
            bot.send_message(chat_id, "✅ Key removed." if removed else "No key exists at that number.", reply_markup=create_admin_keyboard(chat_id))
            return
        if ai_state == "set_prompt":
            if len(value) < 8:
                bot.send_message(chat_id, "Prompt is too short. Send a more detailed prompt or /cancel."); return
            _ai_set_setting("character_prompt", value[:6000])
            _AI_ADMIN_STATE.pop(chat_id, None)
            bot.send_message(chat_id, "✅ Character prompt saved.", reply_markup=create_admin_keyboard(chat_id))
            return

    if text == "/defaultprompt":
        if is_admin(chat_id):
            _ai_set_setting("character_prompt", "")
            _AI_ADMIN_STATE.pop(chat_id, None)
            bot.send_message(chat_id, "Default character prompt restored.")
        return

    # Vinyl Lab numeric CarID prompts must be routed before the generic
    # unknown-command fallback. The menu callback stores this pending mode.
    vinyl_pending_mode = globals().get("_XENORA_VINYL_PENDING", {}).get(chat_id)
    if vinyl_pending_mode == "single_vinyl_test_carid" and text is not None:
        raw_id = (text or "").strip()
        if not raw_id.isdigit():
            bot.send_message(chat_id, "❌ CarID must be numeric. Enter it again, or use /vinyllab_cancel.")
            return
        target_id = int(raw_id)
        try:
            bot.send_message(chat_id, f"⏳ Backing up CarID {target_id}, then testing one vinyl record. Please wait...")
            result = _xv_run_single_vinyl_save_test(chat_id, target_id)
            if result["test_seen"]:
                outcome = "The one-bit test change was read back from the server."
            elif result["original_seen"]:
                outcome = "The server still returned the original vinyl block; the test change was not committed/read back."
            else:
                outcome = "The read-back was inconclusive; do not run another save test yet."
            bot.send_message(chat_id,
                f"🧪 <b>Single-vinyl test finished</b>\nCarID: <code>{target_id}</code>\n"
                f"Records: {result['record_count']} (unchanged count)\n"
                f"Test change observed: <b>{'YES' if result['test_seen'] else 'NO'}</b>\n"
                f"{outcome}\nRestore status: <b>{html.escape(result['restore_status'])}</b>\n"
                f"Test wire SHA256: <code>{result['test_wire_sha256']}</code>\n"
                f"Original wire SHA256: <code>{result['original_wire_sha256']}</code>\n"
                f"POST: <code>{html.escape(str(result['test_post'].get('status', result['test_post'].get('error', 'unknown'))))}</code>\n"
                f"No claim of success is made unless the one-bit change was read back. Keep the backup JSON.", parse_mode="HTML")
        except Exception as exc:
            bot.send_message(chat_id, "❌ Controlled test stopped: " + str(exc)[:350] + "\nNo unverified success is being reported.")
        finally:
            _XENORA_VINYL_PENDING.pop(chat_id, None)
        return
    if vinyl_pending_mode == "replace_carid" and text is not None:
        raw_id = (text or "").strip()
        if not raw_id.isdigit():
            bot.send_message(chat_id, "❌ CarID must be numeric. Enter the target CarID again, or use /vinyllab_cancel.")
            return
        target_id = int(raw_id)
        try:
            count, verified, verify_detail = _xv_import_generated_vinyl_records(chat_id, target_id)
            if verified is True:
                engine_note = ("CPM2 engine packedData was retained; in-game appearance still needs visual confirmation." if chat_id in _XENORA_CPM2_ENGINE_PAYLOADS else "packedData uses the first-sample template; in-game appearance is still experimental.")
                bot.send_message(chat_id, f"✅ Saved and verified {count} vinyl records on CarID {target_id}.\n{verify_detail}\n\n⚠️ {engine_note}")
            elif verified is False:
                bot.send_message(chat_id, f"⚠️ Save endpoint accepted the request, but read-back verification did not match.\nCarID: {target_id}\nExpected records: {count}\nDiagnostic: {verify_detail}\n\nNo claim of a successful in-game replacement is being made.")
            else:
                bot.send_message(chat_id, f"⚠️ Save endpoint accepted the request for {count} records on CarID {target_id}, but read-back verification was unavailable.\nDiagnostic: {verify_detail}\n\nPlease check the car in-game before making more changes.")
        except Exception as exc:
            bot.send_message(chat_id, "❌ Vinyl replacement failed: " + str(exc)[:300])
        finally:
            _XENORA_VINYL_PENDING.pop(chat_id, None)
            _XENORA_VINYL_REPLACE_FILE.pop(chat_id, None)
            _XENORA_CPM2_ENGINE_PAYLOADS.discard(chat_id)
        return
    if vinyl_pending_mode in ("car_export", "car_shapes") and text is not None:
        _xv_process_car_id(message, vinyl_pending_mode)
        return

    if chat_id in user_states:
        state = user_states[chat_id]
        # ====== CPM1 - Stock Cars Chrome: one-car ID ======
        if state.get("awaiting_cpm1_stock_chrome_car_id"):
            raw_id = (text or "").strip()
            if not raw_id.isdigit():
                bot.send_message(chat_id, "❌ CarID must be numeric. Enter it again:")
                return
            user_states[chat_id] = {"cpm1_stock_chrome_mode": "one", "stock_chrome_car_id": str(int(raw_id))}
            bot.send_message(chat_id, "Choose stock-car chrome colour:", reply_markup=cpm1_stock_chrome_colour_keyboard())
            return

        # ====== CPM1 - Add Chrome: one-car ID ======
        if state.get("awaiting_cpm1_chrome_car_id"):
            raw_id = (text or "").strip()
            if not raw_id.isdigit():
                bot.send_message(chat_id, "❌ CarID must be numeric. Enter it again:")
                return
            user_states[chat_id] = {"cpm1_chrome_mode": "one", "chrome_car_id": str(int(raw_id))}
            bot.send_message(chat_id, "Choose chrome colour:", reply_markup=cpm1_chrome_colour_keyboard())
            return

        # ====== CPM1 - Calipers Chrome: one-car ID ======
        if state.get("awaiting_cpm1_calipers_chrome_car_id"):
            raw_id = (text or "").strip()
            if not raw_id.isdigit():
                bot.send_message(chat_id, "❌ CarID must be numeric. Enter it again:")
                return
            user_states[chat_id] = {
                "cpm1_calipers_chrome_mode": "one",
                "calipers_chrome_car_id": str(int(raw_id))
            }
            bot.send_message(
                chat_id,
                "Choose Calipers Chrome colour:",
                reply_markup=cpm1_calipers_chrome_colour_keyboard()
            )
            return

        # ====== CPM1 - Window Chrome: one-car ID ======
        if state.get("awaiting_cpm1_window_chrome_car_id"):
            raw_id = (text or "").strip()
            if not raw_id.isdigit():
                bot.send_message(chat_id, "❌ CarID must be numeric. Enter it again:")
                return
            user_states[chat_id] = {
                "cpm1_window_chrome_mode": "one",
                "window_chrome_car_id": str(int(raw_id))
            }
            bot.send_message(
                chat_id,
                "Choose Window Chrome colour:",
                reply_markup=cpm1_window_chrome_colour_keyboard()
            )
            return

        # ====== CPM1 - Headlight Chrome: one-car ID ======
        if state.get("awaiting_cpm1_headlight_chrome_car_id"):
            raw_id = (text or "").strip()
            if not raw_id.isdigit():
                bot.send_message(chat_id, "❌ CarID must be numeric. Enter it again:")
                return
            user_states[chat_id] = {
                "cpm1_headlight_chrome_mode": "one",
                "headlight_chrome_car_id": str(int(raw_id))
            }
            bot.send_message(
                chat_id,
                "Choose Headlight Chrome colour:",
                reply_markup=cpm1_headlight_chrome_colour_keyboard()
            )
            return

        # ====== CPM1 - Rims Chrome: one-car ID ======
        if state.get("awaiting_cpm1_rims_chrome_car_id"):
            raw_id = (text or "").strip()
            if not raw_id.isdigit():
                bot.send_message(chat_id, "❌ CarID must be numeric. Enter it again:")
                return
            user_states[chat_id] = {
                "cpm1_rims_chrome_mode": "one",
                "rims_chrome_car_id": str(int(raw_id))
            }
            bot.send_message(
                chat_id,
                "Choose Rims Chrome colour:",
                reply_markup=cpm1_rims_chrome_colour_keyboard()
            )
            return

        # ====== CPM1 - Headlight Chrome: one-car ID ======
        if state.get("awaiting_cpm1_headlight_chrome_car_id"):
            raw_id = (text or "").strip()
            if not raw_id.isdigit():
                bot.send_message(chat_id, "❌ CarID must be numeric. Enter it again:")
                return
            user_states[chat_id] = {
                "cpm1_headlight_chrome_mode": "one",
                "headlight_chrome_car_id": str(int(raw_id))
            }
            bot.send_message(
                chat_id,
                "Choose Headlight Chrome colour:",
                reply_markup=cpm1_headlight_chrome_colour_keyboard()
            )
            return

        # ====== CPM1 - Read-only car data export ======
        if state.get('awaiting_car_export_email'):
            email = (text or '').strip()
            if len(email) > 254 or '@' not in email or email.startswith('@') or email.endswith('@') or '.' not in email.rsplit('@', 1)[-1]:
                bot.send_message(chat_id, "❌ Invalid email format. Enter the CPM1 account email again:")
                return
            user_states[chat_id] = {'awaiting_car_export_password': True, 'car_export_email': email}
            bot.send_message(chat_id, "🔑 Enter that CPM1 account password. It is used only for this read-only export and is not saved by this feature:")
            return

        if state.get('awaiting_car_export_password'):
            email = (state.get('car_export_email') or '').strip()
            password = (text or '').strip()
            user_states.pop(chat_id, None)
            if not email or not password:
                bot.send_message(chat_id, "❌ Email or password is missing. Start Export Car Data again.")
                return
            loading = bot.send_message(chat_id, "⏳ Signing in and fetching car records (read-only)...")
            try:
                token, _firebase_uid = verify_user(email, password)
                if not token:
                    bot.edit_message_text("❌ CPM1 login failed. Check the email/password and try again.", chat_id, loading.message_id)
                    return
                result = cpm1_fetch_cars_v2(token)
                if not result.get('success'):
                    error = str(result.get('error') or 'Car fetch request failed')[:180]
                    bot.edit_message_text(f"❌ Could not fetch car records: {error}", chat_id, loading.message_id)
                    return
                cars = result.get('cars')
                if not isinstance(cars, list) or not cars:
                    bot.edit_message_text("⚠️ The car fetch succeeded, but the account returned no car records. No file was created.", chat_id, loading.message_id)
                    return
                export_bytes = json.dumps(cars, ensure_ascii=False, indent=2).encode('utf-8')
                export_file = io.BytesIO(export_bytes)
                export_file.name = 'cpm1_car_data.json'
                bot.delete_message(chat_id, loading.message_id)
                bot.send_document(
                    chat_id,
                    export_file,
                    caption=(f"📄 Read-only CPM1 car data export\n"
                             f"Car records: {len(cars)}\n"
                             "No game data was modified. Keep this file private."),
                    parse_mode=None,
                )
            except Exception as exc:
                try:
                    bot.edit_message_text(
                        f"❌ Car data export failed: {type(exc).__name__}: {str(exc)[:160]}",
                        chat_id, loading.message_id,
                    )
                except Exception:
                    bot.send_message(chat_id, f"❌ Car data export failed: {type(exc).__name__}.")
            return

        # ====== CPM1 - Create Account ======
        if state.get('awaiting_cpm1_signup_email'):
            email = (text or "").strip()
            if len(email) > 254 or '@' not in email or email.startswith('@') or email.endswith('@') or '.' not in email.rsplit('@', 1)[-1]:
                bot.send_message(chat_id, "❌ Invalid email format. Please enter a valid email address.")
                return
            user_states[chat_id] = {"awaiting_cpm1_signup_password": True, "signup_email": email}
            bot.send_message(chat_id, "🔑 Enter a password (at least 6 characters). Use a password you don't use elsewhere:")
            return

        if state.get('awaiting_cpm1_signup_password'):
            password = (text or "").strip()
            email = state.get('signup_email', '').strip()
            if len(password) < 6:
                bot.send_message(chat_id, "❌ Password must be at least 6 characters. Please try again:")
                return
            loading = bot.send_message(chat_id, "⏳ Creating your CPM1 account...")
            result = create_cpm1_account(email, password)
            user_states.pop(chat_id, None)
            if result.get('ok'):
                player_init = run_async(initialize_new_cpm1_player(result))
                save_account(chat_id, result.get('email', email), password, result.get('uid'), "CPM1_Created")
                add_log(chat_id, "Created CPM1 Firebase account")
                back_markup = types.InlineKeyboardMarkup()
                back_markup.row(types.InlineKeyboardButton("🔙 Back to Main Menu", callback_data="back_main"))
                bot.edit_message_text(
                    "✅ *Firebase registration successful!*\n"
                    f"📧 Email: `{result.get('email', email)}`\n🆔 Firebase UID: `{result.get('uid')}`\n\n"
                    "Open CPM1 and sign in with these credentials. Complete email verification if requested.\n"
                    "This confirms Firebase registration only; verify in-game that the profile is playable.",
                    chat_id, loading.message_id, reply_markup=back_markup, parse_mode='Markdown')
            else:
                bot.edit_message_text(f"❌ *CPM1 registration failed:* {result.get('message', 'Unknown error')}", chat_id, loading.message_id, parse_mode='Markdown')
                bot.send_message(chat_id, "You can retry from the CPM1 menu.")
            return

        # ====== CPM1 - Change Email ======
        if state.get('awaiting_cpm1_email'):
            web_uid = user_sessions[chat_id].get('web_uid')
            if not web_uid:
                bot.send_message(chat_id, "❌ **Session expired! Login again.**", parse_mode='Markdown')
                del user_states[chat_id]
                return
            
            new_email = text.strip()
            if '@' not in new_email or '.' not in new_email:
                bot.send_message(chat_id, "❌ **Invalid email format!**", parse_mode='Markdown')
                return
            
            loading_msg = bot.send_message(chat_id, "⏳ **Changing email...**", parse_mode='Markdown')
            result = run_async(nuker.change_email(web_uid, new_email))
            
            if result and result.get("ok"):
                bot.edit_message_text(f"✅ **{result.get('message')}**", chat_id, loading_msg.message_id, parse_mode='Markdown')
                # Update session
                user_sessions[chat_id]['email'] = new_email
            else:
                bot.edit_message_text(f"❌ **Failed to change email!**\n💀 {result.get('message', 'Unknown error')}", chat_id, loading_msg.message_id, parse_mode='Markdown')
            
            del user_states[chat_id]
            show_cpm1_menu(chat_id)
            return

        # ====== CPM1 - Change Password ======
        if state.get('awaiting_cpm1_pass'):
            new_pass = text.strip()
            if len(new_pass) < 6:
                bot.send_message(chat_id, "❌ **Too short! Min 6 characters**", parse_mode='Markdown')
                return
            
            web_uid = user_sessions[chat_id].get('web_uid')
            if not web_uid:
                bot.send_message(chat_id, "❌ **Session expired! Login again.**", parse_mode='Markdown')
                del user_states[chat_id]
                return
            
            loading_msg = bot.send_message(chat_id, "⏳ **Changing password...**", parse_mode='Markdown')
            result = run_async(nuker.change_password(web_uid, new_pass))
            
            if result and result.get("ok"):
                bot.edit_message_text(f"✅ **{result.get('message')}**", chat_id, loading_msg.message_id, parse_mode='Markdown')
                # Update session
                user_sessions[chat_id]['password'] = new_pass
            else:
                bot.edit_message_text(f"❌ **Failed to change password!**\n💀 {result.get('message', 'Unknown error')}", chat_id, loading_msg.message_id, parse_mode='Markdown')
            
            del user_states[chat_id]
            show_cpm1_menu(chat_id)
            return

        # ====== CPM1 - Bulk Clone: validate requested count (1-100) ======
        if state.get('awaiting_bulk_clone_count'):
            raw_count = (text or "").strip()
            try:
                target_count = int(raw_count)
            except (TypeError, ValueError):
                bot.send_message(chat_id, "❌ Please enter a whole number from 1 to 100 (example: 25).")
                return
            if not 1 <= target_count <= 100:
                bot.send_message(chat_id, "❌ Number must be between 1 and 100. Please try again:")
                return
            user_sessions.setdefault(chat_id, {})['bulk_clone_target_count'] = target_count
            user_states[chat_id] = {'awaiting_bulk_clone_source_email': True}
            bot.send_message(
                chat_id,
                f"📦 Bulk Clone target: {target_count} account(s).\n"
                "━━━━━━━━━━━━━━━━━━━━━\n"
                "Enter the email for the source CPM1 account you own:",
            )
            return

        # ====== CPM1 - Bulk Clone (source -> up to 100 auto-created targets) ======
        if state.get('awaiting_bulk_clone_source_email'):
            email = (text or "").strip()
            if len(email) > 254 or '@' not in email or email.startswith('@') or email.endswith('@') or '.' not in email.rsplit('@', 1)[-1]:
                bot.send_message(chat_id, "❌ Invalid source email. Please enter a valid email address:")
                return
            user_sessions.setdefault(chat_id, {})['bulk_clone_source_email'] = email
            user_states[chat_id] = {'awaiting_bulk_clone_source_password': True}
            bot.send_message(chat_id, "🔑 Enter the source account password. Use an account you own or have permission to clone:")
            return

        if state.get('awaiting_bulk_clone_source_password'):
            source_email = user_sessions.get(chat_id, {}).get('bulk_clone_source_email', '').strip()
            source_password = (text or '').strip()
            if not source_email or not source_password:
                bot.send_message(chat_id, "❌ Source email/password is missing. Start Bulk Clone again.")
                user_states.pop(chat_id, None)
                user_sessions.get(chat_id, {}).pop('bulk_clone_source_email', None)
                return
            target_count = int(user_sessions.get(chat_id, {}).get('bulk_clone_target_count', 0) or 0)
            if not 1 <= target_count <= 100:
                bot.send_message(chat_id, "❌ Requested clone count is missing or invalid. Start Bulk Clone again.")
                user_states.pop(chat_id, None)
                user_sessions.get(chat_id, {}).pop('bulk_clone_source_email', None)
                user_sessions.get(chat_id, {}).pop('bulk_clone_target_count', None)
                return
            user_states.pop(chat_id, None)
            user_sessions.get(chat_id, {}).pop('bulk_clone_source_email', None)
            user_sessions.get(chat_id, {}).pop('bulk_clone_target_count', None)
            status_msg = bot.send_message(
                chat_id,
                "⏳ Bulk Clone started\n"
                f"Target: {target_count} successful clones · 5 workers · up to 3 attempts per target slot.\n"
                "Live worker stages and car-save progress will appear here.",
                parse_mode=None,
            )
            threading.Thread(
                target=run_bulk_clone_batch,
                args=(chat_id, source_email, source_password, status_msg.message_id, target_count),
                daemon=True,
            ).start()
            return

        # ====== CPM1 - Clone Account ======
        if state.get('awaiting_clone_source_email'):
            user_sessions[chat_id]['clone_source_email'] = text.strip()
            bot.send_message(chat_id, "🔑 **Enter source account password:**", parse_mode='Markdown')
            user_states[chat_id] = {'awaiting_clone_source_pass': True}
            return
        if state.get('awaiting_clone_source_pass'):
            user_sessions[chat_id]['clone_source_pass'] = text.strip()
            bot.send_message(chat_id, "📧 **Enter target account email:**", parse_mode='Markdown')
            user_states[chat_id] = {'awaiting_clone_target_email': True}
            return
        if state.get('awaiting_clone_target_email'):
            user_sessions[chat_id]['clone_target_email'] = text.strip()
            bot.send_message(chat_id, "🔑 **Enter target account password:**", parse_mode='Markdown')
            user_states[chat_id] = {'awaiting_clone_target_pass': True}
            return
        if state.get('awaiting_clone_target_pass'):
            source_email = user_sessions[chat_id].get('clone_source_email')
            source_pass = user_sessions[chat_id].get('clone_source_pass')
            target_email = user_sessions[chat_id].get('clone_target_email')
            target_pass = text.strip()
            bot.send_message(chat_id, "⏳ **Cloning account...**\n⏱️ May take 1-3 minutes", parse_mode='Markdown')
            def do_clone(cid, se, sp, te, tp):
                result = cpm1_clone_account(se, sp, te, tp)
                if result[0] == True:
                    data = result[1]
                    bot.send_message(cid, get_text(cid, "clone_success", success=data['success'], total=data['total']), parse_mode='Markdown')
                elif result[0] == "partial":
                    data = result[1]
                    bot.send_message(cid, f"⚠️ **Partial clone**\n✅ Success: {data['success']}/{data['total']}\n❌ Failed: {data['fail']}", parse_mode='Markdown')
                else:
                    data = result[1]
                    bot.send_message(cid, get_text(cid, "clone_fail", error=data.get('error', 'Unknown error')), parse_mode='Markdown')
                if cid in user_states:
                    del user_states[cid]
                show_cpm1_menu(cid)
            threading.Thread(target=do_clone, args=(chat_id, source_email, source_pass, target_email, target_pass), daemon=True).start()
            del user_states[chat_id]
            return

        # ====== CPM1 - Unlock Cars ======
        if state.get('awaiting_unlock_email'):
            email = text.strip()
            if '@' not in email or '.' not in email:
                bot.send_message(chat_id, "❌ **Invalid email!**\n📧 Enter a valid email (e.g., user@example.com)", parse_mode='Markdown')
                return
            if chat_id not in user_sessions:
                user_sessions[chat_id] = {}
            user_sessions[chat_id]['unlock_email'] = email
            bot.send_message(chat_id, "🔑 **Enter password:**\n━━━━━━━━━━━━━━━━━━━━━\n🔐 Send password now:", parse_mode='Markdown')
            user_states[chat_id] = {'awaiting_unlock_pass': True}
            return
        
        if state.get('awaiting_unlock_pass'):
            password = text.strip()
            email = user_sessions[chat_id].get('unlock_email')
            if not email:
                bot.send_message(chat_id, "❌ **Error: Email missing! Start over.**", parse_mode='Markdown')
                del user_states[chat_id]
                show_cpm1_menu(chat_id)
                return
            loading_msg = bot.send_message(chat_id, "⏳ **Verifying account...**", parse_mode='Markdown')
            token, uid = verify_user(email, password)
            if not token:
                bot.edit_message_text("❌ **Invalid credentials!** Check email and password.", chat_id, loading_msg.message_id, parse_mode='Markdown')
                if 'unlock_email' in user_sessions[chat_id]:
                    del user_sessions[chat_id]['unlock_email']
                del user_states[chat_id]
                show_cpm1_menu(chat_id)
                return
            user_sessions[chat_id]['unlock_pass'] = password
            user_sessions[chat_id]['unlock_token'] = token
            user_sessions[chat_id]['unlock_uid'] = uid
            bot.edit_message_text(get_text(chat_id, "unlock_cars_prompt", email=email), chat_id, loading_msg.message_id, reply_markup=create_unlock_cars_keyboard(chat_id), parse_mode='Markdown')
            del user_states[chat_id]['awaiting_unlock_pass']
            return
        
        if state.get('awaiting_unlock_manual_cid'):
            try:
                cid = int(text.strip())
                email = user_sessions[chat_id].get('unlock_email')
                password = user_sessions[chat_id].get('unlock_pass')
                if not email or not password:
                    bot.send_message(chat_id, "❌ **Missing data! Start over.**", parse_mode='Markdown')
                    del user_states[chat_id]
                    show_cpm1_menu(chat_id)
                    return
                
                loading_msg = bot.send_message(chat_id, f"⏳ **Injecting car {cid}...**", parse_mode='Markdown')
                result = cpm1_inject_car(email, password, cid)
                
                if result:
                    bot.edit_message_text(f"✅ **Car {cid} injected successfully!**", chat_id, loading_msg.message_id, parse_mode='Markdown')
                else:
                    bot.edit_message_text(f"❌ **Failed to inject car {cid}!**\n💀 Please check credentials or try again.", chat_id, loading_msg.message_id, parse_mode='Markdown')
                
                bot.send_message(chat_id, get_text(chat_id, "unlock_cars_prompt", email=email), reply_markup=create_unlock_cars_keyboard(chat_id), parse_mode='Markdown')
                del user_states[chat_id]['awaiting_unlock_manual_cid']
                
            except ValueError:
                bot.send_message(chat_id, "❌ **Invalid number!** Must be a number.", parse_mode='Markdown')
            return

        # ====== CPM1 - Change ID ======
        if state.get('awaiting_change_id'):
            new_id = text.strip().upper()
            if not new_id:
                bot.send_message(chat_id, "❌ **ID cannot be empty!**", parse_mode='Markdown')
                return
            web_uid = user_sessions[chat_id].get('web_uid')
            if not web_uid:
                bot.send_message(chat_id, "❌ **Session expired! Login again.**", parse_mode='Markdown')
                del user_states[chat_id]
                return
            result = run_async(nuker.change_player_id(web_uid, new_id))
            if result and result.get("ok"):
                bot.send_message(chat_id, get_text(chat_id, "id_changed", new_id=new_id), parse_mode='Markdown')
            else:
                bot.send_message(chat_id, get_text(chat_id, "id_fail") + f"\n💀 {result.get('message', '')}", parse_mode='Markdown')
            del user_states[chat_id]
            show_cpm1_menu(chat_id)
            return

        # ====== CPM1 - Add Money ======
        if state.get('awaiting_money'):
            try:
                amount = int(text.strip().replace(',', '').replace('_', ''))
                if amount <= 0:
                    bot.send_message(chat_id, "❌ **Amount must be greater than 0!**", parse_mode='Markdown')
                    return
                if amount > MAX_MONEY:
                    bot.send_message(chat_id, f"⚠️ **Maximum is {MAX_MONEY:,}**", parse_mode='Markdown')
                    return
            except ValueError:
                bot.send_message(chat_id, "❌ **Enter a valid number!**", parse_mode='Markdown')
                return
            web_uid = user_sessions[chat_id].get('web_uid')
            if not web_uid:
                bot.send_message(chat_id, "❌ **Session expired! Login again.**", parse_mode='Markdown')
                del user_states[chat_id]
                return
            result = run_async(nuker.set_money(web_uid, amount))
            if result and result.get("ok"):
                bot.send_message(chat_id, get_text(chat_id, "money_added", amount=f"{amount:,}"), parse_mode='Markdown')
            else:
                bot.send_message(chat_id, get_text(chat_id, "money_fail") + f"\n💀 {result.get('message', '')}", parse_mode='Markdown')
            del user_states[chat_id]
            show_cpm1_menu(chat_id)
            return

        # ====== CPM1 - Add Coins ======
        if state.get('awaiting_coin'):
            try:
                amount = int(text.strip().replace(',', '').replace('_', ''))
                if amount <= 0:
                    bot.send_message(chat_id, "❌ **Amount must be greater than 0!**", parse_mode='Markdown')
                    return
                if amount > MAX_COIN:
                    bot.send_message(chat_id, f"⚠️ **Maximum is {MAX_COIN:,}**", parse_mode='Markdown')
                    return
            except ValueError:
                bot.send_message(chat_id, "❌ **Enter a valid number!**", parse_mode='Markdown')
                return
            web_uid = user_sessions[chat_id].get('web_uid')
            if not web_uid:
                bot.send_message(chat_id, "❌ **Session expired! Login again.**", parse_mode='Markdown')
                del user_states[chat_id]
                return
            result = run_async(nuker.set_coin(web_uid, amount))
            if result and result.get("ok"):
                bot.send_message(chat_id, get_text(chat_id, "money_added", amount=f"{amount:,} Coins"), parse_mode='Markdown')
            else:
                bot.send_message(chat_id, get_text(chat_id, "money_fail") + f"\n💀 {result.get('message', '')}", parse_mode='Markdown')
            del user_states[chat_id]
            show_cpm1_menu(chat_id)
            return

        # ====== Admin: Time Key - Create ======
        if state.get('awaiting_time_key_hours'):
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            try:
                hours = int(text.strip())
                if hours <= 0:
                    bot.send_message(chat_id, "❌ **Must be greater than 0!**", parse_mode='Markdown')
                    return
                if hours > 720:
                    bot.send_message(chat_id, "⚠️ **Maximum 720 hours (30 days)**", parse_mode='Markdown')
                    return
                
                new_key = create_time_key(hours, chat_id)
                bot.send_message(chat_id, f"✅ **Key created!**\n━━━━━━━━━━━━━━━━━━━━━\n🔑 `{new_key}`\n⏱️ Duration: {hours} hours\n📅 Expires: {(datetime.now() + timedelta(hours=hours)).strftime('%Y-%m-%d %H:%M:%S')}\n━━━━━━━━━━━━━━━━━━━━━\n📌 Send this key to the user", parse_mode='Markdown')
                
                notify_admins(
                    f"⏰ **Time Key Created**\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"🔑 Key: `{new_key}`\n"
                    f"⏱️ Duration: {hours} hours\n"
                    f"👤 By: `{chat_id}`\n"
                    f"📅 Expires: {(datetime.now() + timedelta(hours=hours)).strftime('%Y-%m-%d %H:%M:%S')}"
                )
                
            except ValueError:
                bot.send_message(chat_id, "❌ **Enter a valid number!**", parse_mode='Markdown')
            
            del user_states[chat_id]
            admin_panel(message)
            return

        # ====== Admin: Time Key - Delete ======
        if state.get('awaiting_time_key_delete'):
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            key = text.strip()
            if key in TIME_KEYS:
                del TIME_KEYS[key]
                bot.send_message(chat_id, f"✅ **Deleted key `{key}`**", parse_mode='Markdown')
            else:
                bot.send_message(chat_id, "❌ **Key not found!**", parse_mode='Markdown')
            del user_states[chat_id]
            admin_panel(message)
            return

        # ====== Admin: Broadcast ======
        if state.get('awaiting_broadcast'):
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            count = 0
            for user_id in total_users:
                try:
                    bot.send_message(user_id, f"📢 **Broadcast from Admin**\n\n{text}", parse_mode='Markdown')
                    count += 1
                    time.sleep(0.05)
                except:
                    pass
            bot.send_message(chat_id, f"✅ **Sent to {count} users**", parse_mode='Markdown')
            del user_states[chat_id]
            admin_panel(message)
            return

        # ====== Admin: Manage Keys ======
        if state.get('awaiting_add_key'):
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            key = text.strip()
            if key not in ALLOWED_KEYS:
                ALLOWED_KEYS.append(key)
                bot.send_message(chat_id, f"✅ **Added `{key}`**", parse_mode='Markdown')
            else:
                bot.send_message(chat_id, "❌ **Key already exists!**", parse_mode='Markdown')
            del user_states[chat_id]
            admin_panel(message)
            return

        if state.get('awaiting_delete_key'):
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            key = text.strip()
            if key in ALLOWED_KEYS:
                ALLOWED_KEYS.remove(key)
                bot.send_message(chat_id, f"✅ **Deleted `{key}`**", parse_mode='Markdown')
            else:
                bot.send_message(chat_id, "❌ **Key not found!**", parse_mode='Markdown')
            del user_states[chat_id]
            admin_panel(message)
            return

        # ====== Admin: Ban / Unban ======
        if state.get('awaiting_ban'):
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            try:
                user_id = int(text.strip())
                banned_users.add(user_id)
                bot.send_message(chat_id, f"🚫 **Banned `{user_id}`**", parse_mode='Markdown')
            except:
                bot.send_message(chat_id, "❌ **Invalid user ID!**", parse_mode='Markdown')
            del user_states[chat_id]
            admin_panel(message)
            return

        if state.get('awaiting_unban'):
            if not is_admin(chat_id):
                del user_states[chat_id]
                return
            try:
                user_id = int(text.strip())
                banned_users.discard(user_id)
                bot.send_message(chat_id, f"✅ **Unbanned `{user_id}`**", parse_mode='Markdown')
            except:
                bot.send_message(chat_id, "❌ **Invalid user ID!**", parse_mode='Markdown')
            del user_states[chat_id]
            admin_panel(message)
            return

    if text and text.startswith('/'):
        return

    if not is_banned(chat_id) and check_subscription(chat_id):
        bot.send_message(chat_id, "❌ **Unknown command!**", parse_mode='Markdown')


# ═══════════════════════════════════════════════════════════════════════
# 🎨 XENORA VINYL LAB — integrated from XENORA_CPM_VINYL_LAB_RESEARCH_UPGRADE
# This feature set is experimental/read-only: image output is vector candidates,
# not a confirmed CPM1 import file. Binary/shape labels remain evidence-based.
# ═══════════════════════════════════════════════════════════════════════
import sqlite3 as _xv_sqlite3
import hashlib as _xv_hashlib
import json as _xv_json
import io as _xv_io
import re as _xv_re
import time as _xv_time
import sys as _xv_sys
import types as _xv_types

_XENORA_VINYL_EXPORT_SOURCE = '"""Export CPM1 vinyls with exact Vector3 values and inspect opaque packed data.\n\nVector3 member names are taken from CPM1\'s decoded memorypack schema. The\nmeaning of packedData/shape identifiers is not guessed: raw bytes and safe\nobservations are included so the format can be learned from real samples.\n"""\nfrom __future__ import annotations\nfrom typing import Any\nimport base64\nimport struct\n\ntry:\n    import brotli\nexcept ImportError:  # pragma: no cover - surfaced as a useful decode error\n    brotli = None\n\n\ndef _vector3(value: Any) -> dict[str, Any] | None:\n    if not isinstance(value, dict):\n        return None\n    return {axis: value[axis] for axis in ("x", "y", "z") if axis in value}\n\n\ndef _packed_data_analysis(value: Any) -> dict[str, Any]:\n    """Expose the 64-bit packedData payload without inventing a shape mapping."""\n    try:\n        number = int(value or 0)\n    except (TypeError, ValueError, OverflowError):\n        return {"available": False, "raw_value": value, "shape_id": None,\n                "shape_name": "unknown", "note": "packedData is not an integer"}\n    unsigned = number & 0xFFFFFFFFFFFFFFFF\n    raw = unsigned.to_bytes(8, "little", signed=False)\n    printable = "".join(chr(b) if 32 <= b <= 126 else "." for b in raw)\n    return {\n        "available": value is not None,\n        "integer_signed": number,\n        "integer_unsigned": unsigned,\n        "byte_length": 8,\n        "byte_order": "little-endian (as stored by the CPM1 serializer)",\n        "raw_hex": raw.hex(),\n        "bytes": list(raw),\n        "binary": format(unsigned, "064b"),\n        "printable_ascii_preview": printable,\n        "shape_id": None,\n        "shape_name": "unknown",\n        "note": "Raw packedData preserved. No verified CPM1 shape-ID mapping is available yet.",\n    }\n\n\ndef _shape_analysis(item: dict[str, Any], packed: dict[str, Any]) -> dict[str, Any]:\n    text = str(item.get("text") or "")\n    if text.strip():\n        return {\n            "kind": "text",\n            "label": text,\n            "detected_from": "vinyl.text",\n            "confidence": "direct",\n            "packed_shape_id": packed.get("shape_id"),\n        }\n    return {\n        "kind": "unknown",\n        "label": None,\n        "detected_from": None,\n        "confidence": "unclassified",\n        "packed_shape_id": packed.get("shape_id"),\n        "note": "No text label and no verified packedData-to-shape lookup. Raw bytes are included for future classification.",\n    }\n\n\ndef _enrich_record(item: dict[str, Any], record_index: int, source: str, source_index: int) -> dict[str, Any]:\n    record = dict(item)\n    position = _vector3(item.get("position"))\n    scale_rotation = _vector3(item.get("scaleRotation"))\n    icon_position = _vector3(item.get("iconPosition"))\n    packed = _packed_data_analysis(item.get("packedData"))\n\n    record.update({\n        "record_index": record_index,\n        "source": source,\n        "source_index": source_index,\n        "transform": {\n            "position": position,\n            "scale_rotation": scale_rotation,\n            "icon_position": icon_position,\n        },\n        "position_xyz": position,\n        "scale_rotation_xyz": scale_rotation,\n        "icon_position_xyz": icon_position,\n        # Convenient aliases: x/y/z are the vinyl\'s position, not scale/rotation.\n        "x": position.get("x") if position else None,\n        "y": position.get("y") if position else None,\n        "z": position.get("z") if position else None,\n        "coordinates_complete": all(\n            v is not None and all(a in v for a in ("x", "y", "z"))\n            for v in (position, scale_rotation, icon_position)\n        ),\n        "packed_data_analysis": packed,\n        "shape_analysis": _shape_analysis(item, packed),\n    })\n    return record\n\n\ndef _read_mp_string(raw: bytes, offset: int) -> tuple[str, int]:\n    if offset + 4 > len(raw):\n        raise ValueError("truncated vinyl text length")\n    marker = struct.unpack_from("<i", raw, offset)[0]\n    offset += 4\n    if marker == 0:\n        return "", offset\n    if marker < -1:\n        byte_len = -marker - 1\n        if offset + 4 > len(raw):\n            raise ValueError("truncated vinyl text header")\n        declared = struct.unpack_from("<i", raw, offset)[0]\n        offset += 4\n        # The negative marker stores the UTF-8 byte length. The secondary\n        # length can be a character/UTF-16 count in game-produced blocks,\n        # so it is not required to equal the UTF-8 byte count. Use the\n        # marker for slicing and validate the secondary count is plausible.\n        if declared < 1 or declared > byte_len:\n            raise ValueError(\n                f"invalid vinyl text secondary length (bytes={byte_len}, declared={declared})"\n            )\n    else:\n        byte_len = marker\n    if byte_len < 0 or offset + byte_len > len(raw):\n        raise ValueError("vinyl text extends beyond packed field")\n    value = raw[offset:offset + byte_len].decode("utf-8", errors="replace")\n    return value, offset + byte_len\n\n\ndef _decode_vinyl_record(raw: bytes, offset: int) -> tuple[dict[str, Any], int]:\n    if offset >= len(raw):\n        raise ValueError("missing vinyl record field count")\n    field_count = raw[offset]\n    offset += 1\n    record: dict[str, Any] = {"_fieldCount": field_count}\n    if field_count == 0:\n        return record, offset\n    vectors = []\n    for _ in range(3):\n        if offset + 12 > len(raw):\n            raise ValueError("truncated vinyl Vector3")\n        vectors.append(dict(zip(("x", "y", "z"), struct.unpack_from("<fff", raw, offset))))\n        offset += 12\n    record["position"], record["scaleRotation"], record["iconPosition"] = vectors\n    record["text"], offset = _read_mp_string(raw, offset)\n    if offset + 12 > len(raw):\n        raise ValueError("truncated vinyl color/packedData")\n    record["color"] = struct.unpack_from("<I", raw, offset)[0]\n    record["packedData"] = struct.unpack_from("<q", raw, offset + 4)[0]\n    offset += 12\n    return record, offset\n\n\ndef _decompress_vinyl_field(value: Any) -> bytes:\n    if isinstance(value, (bytes, bytearray)):\n        packed = bytes(value)\n    elif isinstance(value, str):\n        packed = base64.b64decode(value, validate=True)\n    else:\n        raise ValueError("vinyl field is neither decoded data nor base64")\n    if brotli is None:\n        raise ValueError("Brotli dependency is unavailable")\n    return brotli.decompress(packed)\n\n\ndef _decode_body_field(value: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:\n    if isinstance(value, dict):\n        items = value.get("allVynils", value.get("AllVynils"))\n        if isinstance(items, list):\n            return [x for x in items if isinstance(x, dict)], {"decoded": True, "source_format": "object"}\n    if isinstance(value, list):\n        return [x for x in value if isinstance(x, dict)], {"decoded": True, "source_format": "list"}\n    raw = _decompress_vinyl_field(value)\n    if len(raw) < 5:\n        raise ValueError("body vinyl payload is too short")\n    field_count = raw[0]\n    offset = 1\n    records: list[dict[str, Any]] = []\n    if field_count:\n        if offset + 4 > len(raw):\n            raise ValueError("body vinyl payload has no record count")\n        count = struct.unpack_from("<i", raw, offset)[0]\n        offset += 4\n        if count < 0 or count > 100000:\n            raise ValueError("body vinyl payload has invalid record count")\n        for _ in range(count):\n            item, offset = _decode_vinyl_record(raw, offset)\n            records.append(item)\n    # Field 2 contains CarID; retain it for diagnostics without requiring it to exist.\n    car_id = struct.unpack_from("<i", raw, offset)[0] if offset + 4 <= len(raw) else None\n    return records, {"decoded": True, "source_format": "base64+brotli", "field_count": field_count,\n                     "payload_bytes": len(raw), "car_id_in_vinyl_field": car_id,\n                     "unparsed_trailing_bytes": len(raw) - offset - (4 if car_id is not None else 0)}\n\n\ndef _decode_window_field(value: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:\n    if isinstance(value, dict):\n        value = value.get("allVynils", value.get("records", []))\n    if isinstance(value, list):\n        return [x for x in value if isinstance(x, dict)], {"decoded": True, "source_format": "list"}\n    raw = _decompress_vinyl_field(value)\n    if len(raw) < 4:\n        raise ValueError("window vinyl payload is too short")\n    count = struct.unpack_from("<i", raw, 0)[0]\n    if count < 0 or count > 100000:\n        raise ValueError("window vinyl payload has invalid record count")\n    offset = 4\n    records = []\n    for _ in range(count):\n        item, offset = _decode_vinyl_record(raw, offset)\n        records.append(item)\n    return records, {"decoded": True, "source_format": "base64+brotli", "payload_bytes": len(raw),\n                     "unparsed_trailing_bytes": len(raw) - offset}\n\n\ndef collect_vinyl_records(car: dict) -> list[dict[str, Any]]:\n    """Decode CPM1\'s base64+Brotli vinyl fields, then expose every vinyl record."""\n    records: list[dict[str, Any]] = []\n    body_value = car.get("Vynils", car.get("vynils"))\n    if body_value not in (None, "", []):\n        try:\n            body_items, _ = _decode_body_field(body_value)\n            for index, item in enumerate(body_items):\n                records.append(_enrich_record(item, len(records), "Vynils", index))\n        except Exception as exc:\n            raise ValueError(f"Could not decode CPM body Vynils field: {exc}") from exc\n\n    window_value = car.get("WindowVinyls", car.get("windowVinyls", car.get("window_vinyls")))\n    if window_value not in (None, "", []):\n        try:\n            window_items, _ = _decode_window_field(window_value)\n            for index, item in enumerate(window_items):\n                records.append(_enrich_record(item, len(records), "WindowVinyls", index))\n        except Exception as exc:\n            raise ValueError(f"Could not decode CPM WindowVinyls field: {exc}") from exc\n    return records\n'
_XENORA_SHAPE_EXPORT_SOURCE = '"""Conservative CPM1 shape-ID export grouped by body and window vinyl fields.\n\nOnly values explicitly exposed as an ID by the CPM response are called shape_id.\npackedData is retained separately because its shape-ID semantics are not verified.\n"""\nfrom __future__ import annotations\nfrom typing import Any\nfrom collections import defaultdict\n_decode_body_field = _XENORA_VINYL_EXPORT_NS["_decode_body_field"]\n_decode_window_field = _XENORA_VINYL_EXPORT_NS["_decode_window_field"]\n\n_ID_KEYS = ("shapeId", "shapeID", "ShapeID", "ShapeId", "shape_id", "vinylShapeId", "VinylShapeID")\n\n\ndef _shape_entry(item: dict[str, Any], index: int) -> dict[str, Any]:\n    found_key = next((key for key in _ID_KEYS if item.get(key) is not None), None)\n    shape_id = item.get(found_key) if found_key else None\n    entry: dict[str, Any] = {\n        "record_index": index,\n        "shape_id": shape_id,\n        "shape_id_source": found_key,\n        "shape_id_status": "verified_explicit_field" if found_key else "not_exposed_as_explicit_field",\n        "shape_id_verified": found_key is not None,\n    }\n    # Preserve the actual CPM record fields needed for reverse engineering.\n    # packedData may contain the primitive identifier, but its bit layout has\n    # not been proven; never relabel it as a shape ID without evidence.\n    for key in ("packedData", "_fieldCount", "position", "scaleRotation", "iconPosition", "color", "text"):\n        if key in item:\n            entry[key] = item[key]\n    return entry\n\n\n\ndef _signature_groups(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:\n    """Group records by exact packedData value without claiming it is a game shape ID."""\n    groups: dict[str, list[int]] = defaultdict(list)\n    for entry in entries:\n        value = entry.get("packedData")\n        if value is not None:\n            groups[str(value)].append(entry["record_index"])\n    ordered = sorted(groups.items(), key=lambda pair: (int(pair[0]) if pair[0].lstrip("-").isdigit() else pair[0]))\n    return [\n        {\n            "candidate_signature": f"packedData:{value}",\n            "packedData": int(value) if value.lstrip("-").isdigit() else value,\n            "record_count": len(indices),\n            "record_indices": indices,\n            "status": "unverified_packedData_group_not_shape_id",\n        }\n        for value, indices in ordered\n    ]\n\n\ndef collect_shape_ids(car: dict[str, Any]) -> dict[str, Any]:\n    body_value = car.get("Vynils", car.get("vynils"))\n    window_value = car.get("WindowVinyls", car.get("windowVinyls", car.get("window_vinyls")))\n    body_items, body_meta = _decode_body_field(body_value) if body_value not in (None, "", []) else ([], {"decoded": True, "source_format": "absent"})\n    window_items, window_meta = _decode_window_field(window_value) if window_value not in (None, "", []) else ([], {"decoded": True, "source_format": "absent"})\n    body = [_shape_entry(item, i) for i, item in enumerate(body_items)]\n    window = [_shape_entry(item, i) for i, item in enumerate(window_items)]\n    all_entries = body + window\n    body_signatures = _signature_groups(body)\n    window_signatures = _signature_groups(window)\n    return {\n        "car_id": car.get("CarID"),\n        "Body": body,\n        "Window": window,\n        "counts": {"body": len(body), "window": len(window), "total": len(all_entries)},\n        "Body_shape_ids": [x["shape_id"] for x in body if x["shape_id_verified"]],\n        "Window_shape_ids": [x["shape_id"] for x in window if x["shape_id_verified"]],\n        "candidate_shape_signatures": {"Body": body_signatures, "Window": window_signatures},\n        "candidate_signature_counts": {"body": len(body_signatures), "window": len(window_signatures)},\n        "unresolved_shape_id_records": sum(not x["shape_id_verified"] for x in all_entries),\n        "shape_ids_verified": all(x["shape_id_verified"] for x in all_entries) if all_entries else True,\n        "field_decode": {"Vynils": body_meta, "WindowVinyls": window_meta},\n        "note": "Each Body/Window entry is a complete source record. candidate_shape_signatures group exact repeated packedData values for reverse engineering; they are NOT confirmed game shape IDs. Explicit shape IDs are listed separately. No packedData value is interpreted as an ID without controlled evidence.",\n    }\n'
_XENORA_BINARY_PARSER_SOURCE = '\n"""Conservative CPM vinyl container decoder. Unknown bytes are always retained."""\nfrom __future__ import annotations\nimport base64, binascii, json, math, struct\nfrom dataclasses import dataclass, asdict\nfrom typing import Any\n\ntry:\n    import brotli\nexcept Exception:\n    brotli = None\n\nHEADER_SIZE = 5\nMARKER = 0x06\nFLOAT_COUNT = 9\nFLOAT_SIZE = 4\nSTANDARD_RECORD_SIZE = 1 + FLOAT_COUNT * FLOAT_SIZE + 16  # observed: 53\nTRAILER_SIZE = 4\n\n@dataclass\nclass VinylRecord:\n    index: int\n    offset: int\n    marker: int\n    floats: list[float]\n    trailing_hex: str\n    raw_hex: str\n    record_length: int = STANDARD_RECORD_SIZE\n\ndef decode_payload(data: bytes, encoding: str = "auto") -> tuple[bytes, dict]:\n    meta = {"input_bytes": len(data), "base64_decoded": False, "brotli_decompressed": False}\n    raw = data.strip()\n    if encoding in ("auto", "base64"):\n        try:\n            candidate = base64.b64decode(raw, validate=True)\n            if candidate:\n                raw = candidate\n                meta["base64_decoded"] = True\n        except (binascii.Error, ValueError):\n            if encoding == "base64":\n                raise ValueError("Input is not valid Base64")\n    if encoding in ("auto", "brotli", "base64") and brotli is not None:\n        try:\n            candidate = brotli.decompress(raw)\n            if candidate:\n                raw = candidate\n                meta["brotli_decompressed"] = True\n        except Exception:\n            if encoding == "brotli":\n                raise ValueError("Input is not valid Brotli data")\n    elif encoding == "brotli" and brotli is None:\n        raise RuntimeError("Brotli support is unavailable; install Brotli")\n    return raw, meta\n\ndef parse_fixed_records(raw: bytes) -> dict:\n    if len(raw) < HEADER_SIZE:\n        raise ValueError("Binary is shorter than the observed five-byte header")\n    count = int.from_bytes(raw[1:5], "little", signed=False)\n    if count > 100000:\n        raise ValueError(f"Implausible declared record count: {count}")\n    expected = HEADER_SIZE + count * STANDARD_RECORD_SIZE\n    trailer = b""\n    body_end = len(raw)\n    # Exact fixed-size layout with observed 4-byte trailer.\n    if len(raw) == expected + TRAILER_SIZE:\n        trailer = raw[-TRAILER_SIZE:]\n        body_end -= TRAILER_SIZE\n    elif len(raw) == expected:\n        pass\n    elif len(raw) < expected:\n        raise ValueError(f"Truncated binary: expected at least {expected} bytes, got {len(raw)}")\n    # For variable-length records, don\'t guess boundaries. Return opaque bytes for review.\n    if body_end != expected:\n        return {\n            "format_status": "unresolved_variable_length_layout",\n            "header_hex": raw[:HEADER_SIZE].hex(),\n            "declared_record_count": count,\n            "expected_fixed_layout_bytes": expected,\n            "actual_bytes": len(raw),\n            "opaque_payload_hex": raw[HEADER_SIZE:].hex(),\n            "trailer_hex": trailer.hex(),\n            "records": [],\n            "warning": "Length differs from the observed fixed 53-byte layout; record boundaries were not guessed."\n        }\n    records = []\n    pos = HEADER_SIZE\n    for idx in range(count):\n        chunk = raw[pos:pos + STANDARD_RECORD_SIZE]\n        if len(chunk) != STANDARD_RECORD_SIZE:\n            raise ValueError(f"Record {idx} is truncated")\n        marker = chunk[0]\n        vals = list(struct.unpack("<9f", chunk[1:37]))\n        if not all(math.isfinite(v) for v in vals):\n            # Preserve values but flag; NaN/Inf may be malformed or meaningful.\n            warning = True\n        else:\n            warning = False\n        records.append({\n            **asdict(VinylRecord(idx, pos, marker, vals, chunk[37:].hex(), chunk.hex())),\n            "non_finite_float": warning,\n        })\n        pos += STANDARD_RECORD_SIZE\n    return {\n        "format_status": "observed_fixed_layout",\n        "header_hex": raw[:HEADER_SIZE].hex(),\n        "declared_record_count": count,\n        "records_extracted": len(records),\n        "record_size": STANDARD_RECORD_SIZE,\n        "marker_expected": MARKER,\n        "trailer_hex": trailer.hex(),\n        "decompressed_bytes": len(raw),\n        "records": records,\n        "whole_binary_hex": raw.hex(),\n        "warnings": [] if all(r["marker"] == MARKER for r in records) else ["One or more record markers differ from observed 0x06."]\n    }\n\ndef load_decoded_json(data: bytes) -> dict:\n    obj = json.loads(data.decode("utf-8"))\n    if not isinstance(obj, dict) or not isinstance(obj.get("records"), list):\n        raise ValueError("JSON must contain a records array")\n    records = []\n    for i, r in enumerate(obj["records"]):\n        raw_hex = r.get("raw_record_hex") or r.get("complete_record_hex")\n        if raw_hex:\n            chunk = bytes.fromhex(raw_hex)\n            marker = chunk[0] if chunk else None\n            floats = list(struct.unpack("<9f", chunk[1:37])) if len(chunk) >= 37 else []\n            tail = chunk[37:].hex() if len(chunk) >= 37 else ""\n            offset = r.get("byte_offset", r.get("byte_offset_in_decompressed_data"))\n            records.append({\n                "index": i, "offset": offset, "marker": marker,\n                "floats": floats, "trailing_hex": tail,\n                "raw_hex": raw_hex, "record_length": len(chunk),\n            })\n        else:\n            vals = r.get("float_values_9", [r.get(f"float{n}") for n in range(1,10)])\n            tail = r.get("tail_hex", r.get("trailing_16_bytes_hex", ""))\n            records.append({\n                "index": i, "offset": r.get("byte_offset", r.get("byte_offset_in_decompressed_data")),\n                "marker": r.get("field_marker", int(r.get("marker_hex", "06"),16) if r.get("marker_hex") else 6),\n                "floats": vals, "trailing_hex": tail,\n                "raw_hex": raw_hex or "", "record_length": len(raw_hex)//2 if raw_hex else 37+len(tail)//2,\n            })\n    return {\n        "format_status": "decoded_json_observations",\n        "header_hex": obj.get("header_hex"),\n        "declared_record_count": obj.get("declared_record_count"),\n        "records_extracted": len(records),\n        "trailer_hex": obj.get("trailer_hex", obj.get("trailing_bytes_hex", "")),\n        "records": records,\n        "source_metadata": {k:v for k,v in obj.items() if k != "records"},\n    }\n\ndef decode_file(data: bytes, filename: str = "") -> dict:\n    if filename.lower().endswith(".json") or data.lstrip().startswith(b"{"):\n        return load_decoded_json(data)\n    raw, meta = decode_payload(data)\n    result = parse_fixed_records(raw)\n    result["decode_metadata"] = meta\n    return result\n\ndef export_report(result: dict) -> str:\n    lines = [\n        "XENORA CPM VINYL LAB — DECODE REPORT",\n        f"Format status: {result.get(\'format_status\')}",\n        f"Header: {result.get(\'header_hex\')}",\n        f"Declared records: {result.get(\'declared_record_count\')}",\n        f"Extracted records: {result.get(\'records_extracted\')}",\n        f"Trailer: {result.get(\'trailer_hex\')}",\n        "",\n    ]\n    for r in result.get("records", []):\n        lines.append(f"Record {r[\'index\']} offset={r.get(\'offset\')} length={r.get(\'record_length\')} marker={r.get(\'marker\')!r}")\n        lines.append("  floats: " + ", ".join(f"{x:.9g}" if isinstance(x,(int,float)) else str(x) for x in r.get("floats", [])))\n        lines.append("  trailing: " + r.get("trailing_hex", ""))\n        lines.append("  raw: " + r.get("raw_hex", ""))\n    if result.get("warning"): lines += ["", "WARNING: " + result["warning"]]\n    return "\\n".join(lines) + "\\n"\n'
_XENORA_VINYL_ANALYZER_SOURCE = '\n"""Evidence-oriented analysis: hypotheses are labels, never silently promoted to facts."""\nfrom collections import Counter, defaultdict\nimport struct\n\ndef analyze(decoded: dict) -> dict:\n    records = decoded.get("records", [])\n    n = len(records)\n    float_columns = []\n    for j in range(9):\n        vals = [r.get("floats", [None]*9)[j] for r in records if len(r.get("floats", [])) > j]\n        unique = sorted(set(v for v in vals if isinstance(v,(int,float))))\n        float_columns.append({\n            "field": f"float{j+1}", "observations": len(vals),\n            "unique_count": len(unique), "min": min(vals) if vals else None,\n            "max": max(vals) if vals else None,\n            "constant": len(unique) <= 1,\n            "values_preview": unique[:30],\n        })\n    tails = Counter(r.get("trailing_hex","") for r in records)\n    third = [r.get("floats", [None,None,None])[2] for r in records if len(r.get("floats", [])) >= 3]\n    descending_integer = (\n        len(third) > 1 and all(isinstance(v,(int,float)) and float(v).is_integer() for v in third)\n        and all(third[i] - third[i+1] == 1 for i in range(len(third)-1))\n    )\n    return {\n        "record_count": n,\n        "record_lengths": dict(Counter(r.get("record_length") for r in records)),\n        "markers": dict(Counter(r.get("marker") for r in records)),\n        "float_columns": float_columns,\n        "tail_patterns_top": tails.most_common(20),\n        "third_float_descending_integer_sequence": descending_integer,\n        "third_float_hypothesis": (\n            "Observed sequence is descending consecutive integers in this sample; likely ordering/index field, not proof of universal semantics."\n            if descending_integer else "No descending consecutive integer sequence established in this sample."\n        ),\n        "evidence_policy": "Sample-specific observations only; semantic field names remain unconfirmed without controlled paired experiments."\n    }\n\ndef compare(a: dict, b: dict) -> dict:\n    ra, rb = a.get("records", []), b.get("records", [])\n    common = min(len(ra), len(rb))\n    changes = []\n    for i in range(common):\n        x,y=ra[i],rb[i]\n        xf,yf=x.get("floats",[]),y.get("floats",[])\n        fchanges=[]\n        for j,(u,v) in enumerate(zip(xf,yf),1):\n            if u != v: fchanges.append({"field":f"float{j}","a":u,"b":v,"delta":v-u if isinstance(u,(int,float)) and isinstance(v,(int,float)) else None})\n        xa,ya=x.get("raw_hex",""),y.get("raw_hex","")\n        byte_diffs=[]\n        if xa and ya:\n            ba,bb=bytes.fromhex(xa),bytes.fromhex(ya)\n            for off,(u,v) in enumerate(zip(ba,bb)):\n                if u != v: byte_diffs.append({"record_offset":off,"a":f"{u:02x}","b":f"{v:02x}"})\n            if len(ba)!=len(bb): byte_diffs.append({"length_a":len(ba),"length_b":len(bb)})\n        if fchanges or x.get("trailing_hex") != y.get("trailing_hex") or byte_diffs:\n            changes.append({"index":i,"float_changes":fchanges,"tail_a":x.get("trailing_hex"),"tail_b":y.get("trailing_hex"),"byte_diffs":byte_diffs[:500]})\n    return {\n        "record_count_a":len(ra),"record_count_b":len(rb),\n        "header_a":a.get("header_hex"),"header_b":b.get("header_hex"),\n        "trailer_a":a.get("trailer_hex"),"trailer_b":b.get("trailer_hex"),\n        "compared_records":common,"added_records":max(0,len(rb)-len(ra)),\n        "removed_records":max(0,len(ra)-len(rb)),"changed_records":changes,\n        "note":"Byte offsets are relative to each record where raw record hex is available. No semantic interpretation is inferred."\n    }\n\n\ndef byte_offset_profile(decoded: dict) -> dict:\n    """Summarize observed bytes by record-relative offset without assigning meanings."""\n    from collections import Counter\n    records = decoded.get("records", [])\n    rows = []\n    for r in records:\n        hx = r.get("raw_hex") or ""\n        try:\n            rows.append(bytes.fromhex(hx))\n        except ValueError:\n            continue\n    max_len = max((len(x) for x in rows), default=0)\n    offsets = []\n    for off in range(max_len):\n        vals = [row[off] for row in rows if len(row) > off]\n        counts = Counter(vals)\n        offsets.append({\n            "record_offset": off,\n            "observations": len(vals),\n            "unique_values": len(counts),\n            "constant": len(counts) <= 1,\n            "most_common_hex": [{"byte": f"{v:02x}", "count": n} for v, n in counts.most_common(8)],\n        })\n    return {\n        "record_count_with_raw_bytes": len(rows),\n        "max_record_length": max_len,\n        "offsets": offsets,\n        "warning": "Offsets are descriptive only. Variable-length records and unknown field boundaries are not interpreted.",\n    }\n\n\ndef controlled_pair_report(a: dict, b: dict, experiment_label: str = "unspecified") -> dict:\n    """Compare paired records by index and aggregate changed byte offsets."""\n    from collections import Counter\n    base = compare(a, b)\n    counts = Counter()\n    value_pairs = {}\n    for change in base["changed_records"]:\n        for d in change.get("byte_diffs", []):\n            off = d.get("record_offset")\n            if off is not None:\n                counts[off] += 1\n                key = (d["a"], d["b"])\n                value_pairs.setdefault(str(off), Counter())[f\'{key[0]}->{key[1]}\'] += 1\n    base.update({\n        "experiment_label": experiment_label,\n        "changed_byte_offsets_by_record_count": [\n            {"record_offset": off, "records_changed": n,\n             "common_transitions": value_pairs.get(str(off), Counter()).most_common(10)}\n            for off, n in sorted(counts.items())\n        ],\n        "interpretation": "Use repeated isolated experiments to identify correlations. A byte changing in one pair is not enough to establish its meaning.",\n        "pairing_method": "record index only; ensure both exports have the same record order and only the intended property changed.",\n    })\n    return base\n'
_XENORA_IMAGE_PIPELINE_SOURCE = '"""Balanced image-to-vector extraction for XENORA Vinyl Lab.\n\nThe SVG is the detail-preserving vector master. CPM1 text vinyls are a\nseparate, necessarily approximate representation because a CPM1 text record\nstores Unicode text rather than arbitrary SVG path geometry.\n"""\nfrom __future__ import annotations\nimport io\nimport math\nfrom collections import Counter\nfrom typing import Any\nfrom PIL import Image, ImageOps, UnidentifiedImageError\n\nMAX_IMAGE_PIXELS = 24_000_000\nSUPPORTED_FORMATS = {"PNG", "JPEG", "WEBP", "BMP", "TIFF"}\n\n\ndef _open_image(data: bytes, max_side: int) -> tuple[Image.Image, dict[str, Any]]:\n    if not data:\n        raise ValueError("The uploaded image is empty.")\n    try:\n        with Image.open(io.BytesIO(data)) as source:\n            fmt = (source.format or "").upper()\n            if fmt not in SUPPORTED_FORMATS:\n                raise ValueError(f"Unsupported image format: {fmt or \'unknown\'}")\n            width, height = source.size\n            if width <= 0 or height <= 0 or width * height > MAX_IMAGE_PIXELS:\n                raise ValueError("Image dimensions exceed the 24-megapixel processing safety limit.")\n            im = ImageOps.exif_transpose(source).convert("RGBA")\n    except (UnidentifiedImageError, OSError) as exc:\n        raise ValueError("The upload is not a readable image.") from exc\n    original = {"width": im.width, "height": im.height, "format": fmt}\n    im.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)\n    return im, original\n\n\ndef convert_image_to_candidates(data: bytes, *, max_side: int = 1600,\n                                max_colors: int = 24, min_contour_area: float = 1.0,\n                                simplify: float = 0.65) -> dict[str, Any]:\n    """Extract colour contours without destructive blur; return SVG and preview."""\n    max_side = max(128, min(int(max_side), 4096))\n    max_colors = max(2, min(int(max_colors), 256))\n    min_contour_area = max(0.0, float(min_contour_area))\n    simplify = max(0.0, min(4.0, float(simplify)))\n    im, original = _open_image(data, max_side)\n    import numpy as np\n    try:\n        import cv2\n    except ImportError as exc:\n        raise RuntimeError("OpenCV and NumPy are required. Install requirements.txt.") from exc\n\n    rgba = np.asarray(im, dtype=np.uint8)\n    alpha = rgba[:, :, 3]\n    visible = alpha > 8\n    if not np.any(visible):\n        raise ValueError("The image is fully transparent; there are no visible pixels to convert.")\n\n    # Quantize only visible RGB. Transparent pixels are excluded from masks;\n    # their fill colour is merely a neutral placeholder for palette creation.\n    rgb_array = rgba[:, :, :3].copy()\n    visible_rgb = rgb_array[visible]\n    fill_rgb = np.median(visible_rgb, axis=0).astype(np.uint8)\n    rgb_array[~visible] = fill_rgb\n    quantized = Image.fromarray(rgb_array, "RGB").quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT)\n    labels = np.asarray(quantized, dtype=np.uint8)\n    palette = quantized.getpalette() or []\n    counts = Counter(int(v) for v in labels[visible].ravel())\n    height, width = labels.shape\n    layers: list[dict[str, Any]] = []\n    svg_groups: list[str] = []\n\n    # No median blur or adaptive region dropping: keep fine edges and small\n    # components in the SVG master. Simplification is geometric and modest.\n    for palette_index, pixel_count in counts.most_common(max_colors):\n        color = palette[palette_index * 3:palette_index * 3 + 3]\n        if len(color) != 3:\n            continue\n        color = [int(max(0, min(255, c))) for c in color]\n        hex_color = "#%02X%02X%02X" % tuple(color)\n        mask = ((labels == palette_index) & visible).astype("uint8") * 255\n        contours, hierarchy = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)[-2:]\n        if hierarchy is None:\n            continue\n        hierarchy = hierarchy[0]\n        shapes = []\n        for contour_index, contour in enumerate(contours):\n            if int(hierarchy[contour_index][3]) != -1:\n                continue\n            area = abs(float(cv2.contourArea(contour)))\n            if area < min_contour_area:\n                continue\n            perimeter = float(cv2.arcLength(contour, True))\n            epsilon = simplify\n            approx = cv2.approxPolyDP(contour, epsilon, True).reshape(-1, 2)\n            if len(approx) < 3:\n                # Keep the source contour if approximation collapses a tiny feature.\n                approx = contour.reshape(-1, 2)\n            if len(approx) < 3:\n                continue\n            x, y, w, h = cv2.boundingRect(contour)\n            moments = cv2.moments(contour)\n            centroid = ([round(moments["m10"] / moments["m00"], 3),\n                         round(moments["m01"] / moments["m00"], 3)] if moments["m00"]\n                        else [round(x + w / 2, 3), round(y + h / 2, 3)])\n            point_list = [[int(px), int(py)] for px, py in approx]\n            normalized = [[round(px / max(1, width - 1), 7), round(py / max(1, height - 1), 7)] for px, py in point_list]\n            path_d = "M " + " L ".join(f"{px} {py}" for px, py in point_list) + " Z"\n            child_indices = []\n            child = int(hierarchy[contour_index][2])\n            while child != -1:\n                child_indices.append(child)\n                child = int(hierarchy[child][0])\n            for child_index in child_indices:\n                child_contour = contours[child_index]\n                child_approx = cv2.approxPolyDP(child_contour, epsilon, True).reshape(-1, 2)\n                if len(child_approx) >= 3:\n                    path_d += " M " + " L ".join(f"{int(px)} {int(py)}" for px, py in child_approx) + " Z"\n            shapes.append({\n                "area_pixels": round(area, 3), "perimeter_pixels": round(perimeter, 3),\n                "bounds": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},\n                "bounds_normalized_0_1": {"x": round(x / width, 7), "y": round(y / height, 7),\n                                          "width": round(w / width, 7), "height": round(h / height, 7)},\n                "centroid_pixels": centroid, "hole_count": len(child_indices),\n                "points_pixels": point_list, "points_normalized_0_1": normalized,\n                "svg_path": path_d,\n            })\n        if shapes:\n            layers.append({"layer_index": len(layers), "palette_index": int(palette_index),\n                           "color_rgb": color, "color_hex": hex_color,\n                           "visible_pixel_count": int(pixel_count), "shapes": shapes})\n            svg_groups.extend(f\'<path d="{sh["svg_path"]}" fill="{hex_color}" fill-rule="evenodd"/>\' for sh in shapes)\n\n    shape_count = sum(len(layer["shapes"]) for layer in layers)\n    if not layers:\n        raise ValueError("No usable contours were detected. Try an image with visible contrast.")\n    svg = (\'<?xml version="1.0" encoding="UTF-8"?>\\n\'\n           f\'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">\\n\'\n           + "\\n".join(svg_groups) + "\\n</svg>\\n")\n    preview = quantized.convert("RGBA")\n    preview.putalpha(im.getchannel("A"))\n    preview_buffer = io.BytesIO()\n    preview.save(preview_buffer, format="PNG", optimize=True)\n    # Adaptive Unicode-geometric mosaic: one independently coloured glyph per tile.\n    aspect = width / max(1, height)\n    tile_cols = max(1, int(round(math.sqrt(279 * aspect))))\n    tile_rows = max(1, int(math.ceil(279 / tile_cols)))\n    tile_count = 279\n    geometric_glyphs = {\n        "circle": ["●", "○", "◉", "◎", "◌", "◍", "◐", "◑"],\n        "square": ["■", "□", "▣", "▤", "▥", "▦", "▧", "▨", "▩"],\n        "triangle": ["▲", "△", "▼", "▽", "◀", "◁", "▶", "▷"],\n        "diamond": ["◆", "◇", "◈", "◊"],\n        "horizontal": ["▬", "▰", "▱", "━", "─", "═", "▄", "▀"],\n        "vertical": ["▮", "▯", "┃", "│", "║", "▌", "▐"],\n        "texture": ["█", "▓", "▒", "░", "▞", "▚", "▛", "▜", "▟", "▙", "▖", "▗", "▘", "▝"],\n        "detail": ["✦", "✧", "✶", "✷", "✸", "✹", "✺", "✳", "✴", "✻", "✼", "❖", "❈"]\n    }\n    vinyl_tiles = []\n    for row in range(tile_rows):\n        row_count = min(tile_cols, tile_count - len(vinyl_tiles))\n        for col in range(row_count):\n            if len(vinyl_tiles) >= tile_count:\n                break\n            x0 = int(round(col * width / row_count)); x1 = max(x0 + 1, int(round((col + 1) * width / row_count)))\n            y0 = int(round(row * height / tile_rows)); y1 = max(y0 + 1, int(round((row + 1) * height / tile_rows)))\n            patch = rgba[y0:min(height, y1), x0:min(width, x1), :3].astype(np.float32)\n            if patch.size == 0:\n                continue\n            mean = patch.reshape(-1, 3).mean(axis=0)\n            red, green, blue = [int(round(v)) for v in mean]\n            gray = patch.mean(axis=2)\n            gy, gx = np.gradient(gray) if min(gray.shape) > 1 else (np.zeros_like(gray), np.zeros_like(gray))\n            edge_x = float(np.mean(np.abs(gx))); edge_y = float(np.mean(np.abs(gy)))\n            contrast = float(np.std(gray)); luminance = 0.2126 * red + 0.7152 * green + 0.0722 * blue\n            tile_aspect = (x1 - x0) / max(1, y1 - y0)\n            if contrast > 48:\n                family = "texture"\n            elif edge_x > edge_y * 1.35:\n                family = "horizontal"\n            elif edge_y > edge_x * 1.35:\n                family = "vertical"\n            elif contrast > 18 and 0.65 <= edge_x / max(0.001, edge_y) <= 1.55:\n                family = "triangle" if luminance < 140 else "detail"\n            elif 0.78 <= tile_aspect <= 1.28:\n                family = "square" if luminance < 75 else ("circle" if luminance > 205 else "diamond")\n            elif tile_aspect > 1.28:\n                family = "horizontal"\n            else:\n                family = "vertical"\n            glyphs = geometric_glyphs[family]\n            selector = int((luminance / 256.0 * 3 + contrast / 96.0 * 2 + (edge_x + edge_y) / 48.0) * 7) % len(glyphs)\n            glyph = glyphs[selector]\n            detail_scale = 0.88 if contrast > 58 else (1.04 if contrast < 12 else 1.0)\n            vinyl_tiles.append({\n                "glyph": glyph, "glyph_family": family, "color_rgb": [red, green, blue],\n                "center_normalized": [round((col + 0.5) / row_count, 7), round((row + 0.5) / tile_rows, 7)],\n                "cell_normalized": [round((1.0 / row_count) * detail_scale, 7), round((1.0 / tile_rows) * detail_scale, 7)],\n                "rotation_degrees": 0.0,\n                "source_bounds": [x0, y0, min(width, x1), min(height, y1)],\n                "local_contrast": round(contrast, 3), "edge_strength": round(edge_x + edge_y, 3)\n            })\n        if len(vinyl_tiles) >= tile_count:\n            break\n    mosaic_svg_items = []\n    for tile in vinyl_tiles:\n        cx, cy = tile["center_normalized"]\n        x = cx * width; y = cy * height\n        cell_w = tile["cell_normalized"][0] * width\n        cell_h = tile["cell_normalized"][1] * height\n        half_w = cell_w * 0.42; half_h = cell_h * 0.42\n        fill = "#%02X%02X%02X" % tuple(tile["color_rgb"])\n        family = tile["glyph_family"]\n        glyph = tile["glyph"]\n        # Draw scalable vector primitives for a reliable preview even when\n        # the host computer lacks the game\'s Unicode font.\n        if family == "circle":\n            element = f\'<circle cx="{x:.3f}" cy="{y:.3f}" r="{min(half_w, half_h):.3f}" fill="{fill}"/>\'\n        elif family == "square":\n            element = f\'<rect x="{x-half_w:.3f}" y="{y-half_h:.3f}" width="{2*half_w:.3f}" height="{2*half_h:.3f}" fill="{fill}"/>\'\n        elif family == "triangle":\n            element = f\'<polygon points="{x:.3f},{y-half_h:.3f} {x+half_w:.3f},{y+half_h:.3f} {x-half_w:.3f},{y+half_h:.3f}" fill="{fill}"/>\'\n        elif family == "diamond":\n            element = f\'<polygon points="{x:.3f},{y-half_h:.3f} {x+half_w:.3f},{y:.3f} {x:.3f},{y+half_h:.3f} {x-half_w:.3f},{y:.3f}" fill="{fill}"/>\'\n        elif family == "horizontal":\n            element = f\'<rect x="{x-half_w:.3f}" y="{y-half_h*0.45:.3f}" width="{2*half_w:.3f}" height="{0.9*half_h:.3f}" fill="{fill}"/>\'\n        elif family == "vertical":\n            element = f\'<rect x="{x-half_w*0.45:.3f}" y="{y-half_h:.3f}" width="{0.9*half_w:.3f}" height="{2*half_h:.3f}" fill="{fill}"/>\'\n        elif family == "detail":\n            element = f\'<path d="M {x:.3f},{y-half_h:.3f} L {x+half_w*.25:.3f},{y-half_h*.25:.3f} L {x+half_w:.3f},{y:.3f} L {x+half_w*.25:.3f},{y+half_h*.25:.3f} L {x:.3f},{y+half_h:.3f} L {x-half_w*.25:.3f},{y+half_h*.25:.3f} L {x-half_w:.3f},{y:.3f} L {x-half_w*.25:.3f},{y-half_h*.25:.3f} Z" fill="{fill}"/>\'\n        else:\n            element = (f\'<rect x="{x-half_w:.3f}" y="{y-half_h:.3f}" width="{2*half_w:.3f}" height="{2*half_h:.3f}" fill="{fill}"/>\'\n                       f\'<path d="M {x-half_w:.3f},{y+half_h:.3f} L {x+half_w:.3f},{y-half_h:.3f}" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="1"/>\')\n        mosaic_svg_items.append(f\'<g data-glyph="{glyph}" data-family="{family}">{element}</g>\')\n    vinyl_mosaic_svg = (f\'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">\'\n                        + \'\'.join(mosaic_svg_items) + \'</svg>\')\n    return {\n        "status": "vector_candidates_generated",\n        "format_status": "svg_vector_master_and_cpm1_text_candidate",\n        "original_image": original, "processed_size": {"width": width, "height": height},\n        "settings": {"quality": "balanced", "max_colors": max_colors,\n                     "min_contour_area": min_contour_area, "simplify": simplify,\n                     "max_vinyl_records": 279, "destructive_median_blur": False},\n        "layer_count": len(layers), "shape_count": shape_count,\n        "geometry_summary": {"coordinate_system": "image_pixels_top_left_origin",\n                              "normalized_range": [0.0, 1.0],\n                              "holes_preserved_in_svg": True,\n                              "transparent_pixels_ignored": True,\n                              "svg_contains_all_extracted_shapes": True},\n        "layers": layers, "svg_preview": svg, "preview_png": preview_buffer.getvalue(),\n        "vinyl_tiles": vinyl_tiles, "vinyl_mosaic_svg": vinyl_mosaic_svg,\n        "vinyl_grid": {"columns": tile_cols, "rows": tile_rows, "tile_count": len(vinyl_tiles)},\n        "vinyl_engine": {"method": "adaptive_unicode_geometric_mosaic", "glyph_families": sorted(geometric_glyphs),\n                         "independent_tile_colors": True, "independent_tile_scales": True,\n                         "max_records": 279, "record_count": len(vinyl_tiles)},\n        "compatibility_warning": ("SVG preserves the extracted vector geometry. CPM1 text vinyl records can only approximate "\n                                  "contours with Unicode glyphs; in-game glyph/font and packedData support require a real-game test."),\n    }\n\n\ndef inspect_image(data: bytes, max_side: int = 1600, colors: int = 24, simplify: float = 0.65) -> dict[str, Any]:\n    result = convert_image_to_candidates(data, max_side=max_side, max_colors=colors, simplify=simplify)\n    result.pop("preview_png", None)\n    return result\n'
# Load embedded feature modules in dependency order.  Keep each module in
# sys.modules so imports, dataclasses, and module-level references resolve.
def _xv_load_module(source, module_name):
    module = _xv_types.ModuleType(module_name)
    module.__file__ = f"<{module_name}>"
    # Embedded feature sources intentionally share the parent script's
    # already-loaded helper namespaces. Copy public globals, but preserve
    # this module's own __name__/__package__ metadata.
    module.__dict__.update({
        key: value for key, value in globals().items()
        if not key.startswith("__")
    })
    module.__dict__["__name__"] = module_name
    module.__dict__["__file__"] = module.__file__
    _xv_sys.modules[module_name] = module
    try:
        exec(compile(source, module.__file__, "exec"), module.__dict__)
    except Exception:
        _xv_sys.modules.pop(module_name, None)
        raise
    return module.__dict__

_XENORA_VINYL_EXPORT_NS = _xv_load_module(
    _XENORA_VINYL_EXPORT_SOURCE, "_xenora_vinyl_export"
)
_XENORA_SHAPE_EXPORT_NS = _xv_load_module(
    _XENORA_SHAPE_EXPORT_SOURCE, "_xenora_shape_export"
)
_XENORA_BINARY_PARSER_NS = _xv_load_module(
    _XENORA_BINARY_PARSER_SOURCE, "_xenora_binary_parser"
)
_XENORA_VINYL_ANALYZER_NS = _xv_load_module(
    _XENORA_VINYL_ANALYZER_SOURCE, "_xenora_vinyl_analyzer"
)
_XENORA_IMAGE_NS = _xv_load_module(
    _XENORA_IMAGE_PIPELINE_SOURCE, "_xenora_image_pipeline"
)

_XV_DB_PATH = os.getenv("XENORA_VINYL_DB_PATH", "xenora_vinyl_lab.db")
def _xv_db_init():
    with _xv_sqlite3.connect(_XV_DB_PATH) as con:
        con.execute("CREATE TABLE IF NOT EXISTS samples (id INTEGER PRIMARY KEY, owner_id TEXT, name TEXT, kind TEXT, sha256 TEXT, metadata_json TEXT, created_at REAL)")
def _xv_save_sample(uid, name, kind, raw, metadata):
    _xv_db_init()
    with _xv_sqlite3.connect(_XV_DB_PATH) as con:
        con.execute("INSERT INTO samples(owner_id,name,kind,sha256,metadata_json,created_at) VALUES(?,?,?,?,?,?)",
                    (str(uid), name, kind, _xv_hashlib.sha256(raw).hexdigest(), _xv_json.dumps(metadata, ensure_ascii=False, default=str), _xv_time.time()))
def _xv_send_json(chat_id, filename, payload, caption=None):
    data = _xv_io.BytesIO(_xv_json.dumps(payload, ensure_ascii=False, indent=2, default=str).encode("utf-8"))
    data.name = filename
    bot.send_document(chat_id, data, caption=caption)
def _xv_cpm1_auth(chat_id):
    session = user_sessions.get(chat_id, {})
    if not session.get("logged_in") or session.get("version") != "1":
        return None, "Login to CPM1 first from the CPM1 menu."
    web_uid = session.get("web_uid")
    if not web_uid:
        return None, "Your CPM1 session is missing. Please log in again."
    try:
        ok, message, token = run_async(nuker.get_auth(web_uid))
        if not ok or not token:
            return None, "CPM1 session refresh failed: " + str(message)[:160]
        return token, None
    except Exception as exc:
        return None, "Could not refresh CPM1 session: " + str(exc)[:160]

def create_vinyl_lab_keyboard():
    m = types.InlineKeyboardMarkup(row_width=2)
    m.row(types.InlineKeyboardButton("🖼️ Image → Vector", callback_data="vinyl_image"),
          types.InlineKeyboardButton("🚘 My Garage", callback_data="vinyl_garage"))
    m.row(types.InlineKeyboardButton("🎨 CPM2 Image Engine → CPM1", callback_data="vinyl_cpm2_image"))
    m.row(types.InlineKeyboardButton("📦 Export Vinyl Records", callback_data="vinyl_export"),
          types.InlineKeyboardButton("🔷 Shape ID Report", callback_data="vinyl_shapes"))
    m.row(types.InlineKeyboardButton("📥 Decode Sample", callback_data="vinyl_decode"),
          types.InlineKeyboardButton("📊 Analyze Sample", callback_data="vinyl_analyze"))
    m.row(types.InlineKeyboardButton("⚖️ Compare Samples", callback_data="vinyl_compare"),
          types.InlineKeyboardButton("🧬 Byte Offset Audit", callback_data="vinyl_byteaudit"))
    m.row(types.InlineKeyboardButton("🧪 Controlled Experiment", callback_data="vinyl_experiment"),
          types.InlineKeyboardButton("📚 Sample History", callback_data="vinyl_history"))
    m.row(types.InlineKeyboardButton("🧪 Test Single Vinyl Save", callback_data="vinyl_single_test"))
    m.row(types.InlineKeyboardButton("🚘 Replace Car Vinyl", callback_data="vinyl_replace"))
    m.row(types.InlineKeyboardButton("🔙 Back to CPM1", callback_data="vinyl_back"))
    return m

def _xv_show_lab(chat_id):
    bot.send_message(chat_id,
        "🎨 <b>XENORA CPM1 VINYL LAB</b>\n\n"
        "Logo conversion analyses the shapes, colours and letters of a car logo and creates placed CPM1 vinyls: Unicode shapes for the shapes, real text for the text (max 10 characters per vinyl).\n"
        "Record fields are binary-round-trip checked; exact game glyph/font support and the sample packedData value still require an in-game test.\n\n"
        "Choose a tool:", reply_markup=create_vinyl_lab_keyboard(), parse_mode="HTML")

def _xv_handle_callback(call):
    chat_id, data = call.message.chat.id, call.data
    if data == "vinyl_back":
        show_cpm1_menu(chat_id)
        return True
    if data == "vinyl_lab":
        _xv_show_lab(chat_id); return True
    if not (user_sessions.get(chat_id, {}).get("logged_in") and user_sessions.get(chat_id, {}).get("version") == "1"):
        bot.send_message(chat_id, "❌ Login to CPM1 first.")
        return True
    if data == "vinyl_image":
        _XENORA_VINYL_PENDING[chat_id] = "image"
        bot.send_message(chat_id, "Send a PNG/JPG/WEBP/BMP/TIFF image (max 20 MB). OpenRouter Vision will detect the shapes, colors, text and their XYZ placement, then show your garage CarIDs for automatic save. Maximum 279 vinyl records. Use /vinyllab_cancel to cancel.")
    elif data == "vinyl_cpm2_image":
        _XENORA_VINYL_PENDING[chat_id] = "cpm2_image"
        bot.send_message(chat_id,
            "🎨 <b>CPM2 Image Engine → CPM1</b>\n\n"
            "Upload a PNG/JPG/WEBP/BMP/TIFF image (max 20 MB). This uses CPM2's original 18×18 image-to-vinyl engine, 16-colour quantization, alpha handling, horizontal run merging, panel geometry and packedData.\n"
            "The resulting records will be loaded/saved using CPM1's own workflow. Maximum: 279 records.\n\n"
            "After preview, send the target CPM1 CarID. Use /vinyllab_cancel to cancel.", parse_mode="HTML")
    elif data == "vinyl_garage":
        token, err = _xv_cpm1_auth(chat_id)
        if err: bot.send_message(chat_id, "❌ " + err); return True
        cars = cpm1_get_cars(token)
        if cars is None: bot.send_message(chat_id, "❌ Could not retrieve the CPM1 garage."); return True
        lines = ["🚘 <b>Your CPM1 garage</b>"]
        for car in cars[:80]:
            if isinstance(car, dict): lines.append("• <code>" + str(car.get("CarID", "?")) + "</code> — " + str(car.get("Name") or car.get("carName") or "Car")[:50])
        lines.append("\nUse Export Vinyl Records or Shape ID Report and enter a CarID.")
        bot.send_message(chat_id, "\n".join(lines), parse_mode="HTML")
    elif data in ("vinyl_export", "vinyl_shapes"):
        _XENORA_VINYL_PENDING[chat_id] = "car_export" if data == "vinyl_export" else "car_shapes"
        bot.send_message(chat_id, "Send the numeric CPM1 CarID to export.")
    elif data == "vinyl_single_test":
        _XENORA_VINYL_PENDING[chat_id] = "single_vinyl_test_carid"
        bot.send_message(chat_id,
            "🧪 <b>Single-vinyl save test</b>\n\n"
            "Send the numeric CarID. The bot will back up its original Vynils block, change only the lowest color bit of the first existing record, save and read it back, then immediately restore the original block if a change is detected.\n\n"
            "A backup JSON will be sent to you before the save request. Use a car you can safely test.", parse_mode="HTML")
    elif data == "vinyl_replace":
        _XENORA_VINYL_PENDING[chat_id] = "replace_upload"
        _XENORA_VINYL_REPLACE_FILE.pop(chat_id, None)
        bot.send_message(chat_id,
            "🚘 <b>Replace Car Vinyl</b>\n\n"
            "Upload the generated <code>xenora_cpm1_vinyl_records.json</code> file.\n"
            "The generated records use a provisional sample packedData value (5460722177). "
            "This is a sample-template assumption, not a confirmed shape mapping; verify the result in-game before further edits.\n\n"
            "Use /vinyllab_cancel to cancel.", parse_mode="HTML")
    elif data in ("vinyl_decode", "vinyl_analyze", "vinyl_byteaudit"):
        _XENORA_VINYL_PENDING[chat_id] = data.replace("vinyl_", "")
        bot.send_message(chat_id, "Upload the vinyl sample file now. Use /vinyllab_cancel to cancel.")
    elif data in ("vinyl_compare", "vinyl_experiment"):
        _XENORA_VINYL_PENDING[chat_id] = "compare_first"
        _XENORA_VINYL_FIRST.pop(chat_id, None)
        _XENORA_VINYL_LABEL[chat_id] = "controlled experiment" if data == "vinyl_experiment" else "sample comparison"
        bot.send_message(chat_id, "Upload the BASELINE sample first. Then upload the changed sample. Keep record order the same and change only one thing.")
    elif data == "vinyl_history":
        _xv_db_init()
        with _xv_sqlite3.connect(_XV_DB_PATH) as con:
            rows = con.execute("SELECT name,kind,created_at FROM samples WHERE owner_id=? ORDER BY id DESC LIMIT 15", (str(chat_id),)).fetchall()
        if not rows: bot.send_message(chat_id, "No Vinyl Lab samples saved yet.")
        else:
            lines = ["<b>Recent Vinyl Lab samples</b>"]
            for name,kind,created in rows: lines.append("• " + str(name)[:70] + " — " + str(kind) + " — " + datetime.fromtimestamp(created).strftime("%Y-%m-%d %H:%M"))
            bot.send_message(chat_id, "\n".join(lines), parse_mode="HTML")
    return True

_XENORA_VINYL_PENDING = {}
_XENORA_VINYL_FIRST = {}
_XENORA_VINYL_LABEL = {}
_XENORA_VINYL_REPLACE_FILE = {}
_XENORA_CPM2_ENGINE_PAYLOADS = set()  # trusted in-memory marker; uploaded JSON cannot enable empty text records
_XV_MAX_UPLOAD = 20 * 1024 * 1024

def _xv_file_bytes(message):
    if message.photo:
        obj = message.photo[-1]; file_id = obj.file_id; name = "telegram_photo.jpg"; mime = "image/jpeg"; size = obj.file_size or 0
    else:
        obj = message.document; file_id = obj.file_id; name = obj.file_name or "upload.bin"; mime = obj.mime_type or "application/octet-stream"; size = obj.file_size or 0
    if size > _XV_MAX_UPLOAD: raise ValueError("Upload exceeds 20 MB.")
    info = bot.get_file(file_id); raw = bot.download_file(info.file_path)
    if len(raw) > _XV_MAX_UPLOAD: raise ValueError("Downloaded file exceeds 20 MB.")
    return name, raw, mime


def _xv_build_cpm2_image_records(image_bytes):
    """Port of CPM2 image_vinyl_engine.build_vinyl_from_image; CPM1 handles all I/O."""
    import numpy as np
    from PIL import Image, ImageDraw

    # These presets and generation rules are copied from the CPM2 image engine.
    presets = {
        "center": (-0.50, 0.50, -0.50, 0.50, 5.0),
        "hood": (-0.35, 0.35, -0.35, 0.35, 5.0),
        "roof": (-0.30, 0.30, -0.30, 0.30, 5.0),
        "side_left": (-0.55, 0.55, -0.25, 0.25, 4.5),
        "side_right": (-0.55, 0.55, -0.25, 0.25, 4.5),
    }
    grid_w, grid_h = 18, 18
    max_layers, palette_colors = 279, 16
    panel, packed_data, alpha_threshold = "center", 2437677056, 40
    merge_horizontal_runs = True
    x_min, x_max, y_min, y_max, scale_xy = presets[panel]

    with Image.open(io.BytesIO(image_bytes)) as source:
        raw_img = source.convert("RGBA")
    resized = raw_img.resize((grid_w, grid_h), Image.Resampling.LANCZOS)
    alpha = resized.getchannel("A")
    quantized = resized.convert("RGB").quantize(colors=palette_colors, method=Image.Quantize.MEDIANCUT).convert("RGB")
    quantized.putalpha(alpha)
    arr = np.asarray(quantized)

    cell_dx = (x_max - x_min) / max(1, grid_w)
    cell_dy = (y_max - y_min) / max(1, grid_h)
    preview_scale = 26
    preview_img = Image.new("RGBA", (grid_w * preview_scale, grid_h * preview_scale), (24, 24, 28, 255))
    draw = ImageDraw.Draw(preview_img)
    for row in range(grid_h):
        for col in range(grid_w):
            bg = (34, 34, 40, 255) if (row + col) % 2 == 0 else (26, 26, 32, 255)
            draw.rectangle([col*preview_scale, row*preview_scale, (col+1)*preview_scale-1, (row+1)*preview_scale-1], fill=bg)

    records, preview_boxes = [], []
    for row in range(grid_h):
        py = y_max - (row + 0.5) * cell_dy
        col = 0
        while col < grid_w:
            r, g, b, a = [int(v) for v in arr[row, col]]
            if a < alpha_threshold:
                col += 1
                continue
            run_len = 1
            if merge_horizontal_runs:
                while col + run_len < grid_w:
                    nr, ng, nb, na = [int(v) for v in arr[row, col + run_len]]
                    if na >= alpha_threshold and (nr, ng, nb, na) == (r, g, b, a):
                        run_len += 1
                    else:
                        break
            center_col = col + (run_len / 2.0)
            px = x_min + center_col * cell_dx
            pz = float(len(records)) * 0.001
            pos = {"x": float(px), "y": float(py), "z": float(pz)}
            sr = {"x": float(scale_xy * run_len), "y": float(scale_xy), "z": 0.0}
            color_int = ((a & 255) << 24) | ((r & 255) << 16) | ((g & 255) << 8) | (b & 255)
            records.append({
                "_fieldCount": 6, "position": pos, "scaleRotation": sr,
                "iconPosition": dict(pos), "text": "", "color": color_int,
                "packedData": int(packed_data),
            })
            preview_boxes.append((col*preview_scale, row*preview_scale,
                                  (col+run_len)*preview_scale-1, (row+1)*preview_scale-1,
                                  (r, g, b, a)))
            if len(records) >= max_layers:
                break
            col += run_len
        if len(records) >= max_layers:
            break
    for x0, y0, x1, y1, rgba in preview_boxes:
        draw.rectangle([x0, y0, x1, y1], fill=rgba)
    out = io.BytesIO()
    preview_img.save(out, format="PNG")
    if not records:
        raise ValueError("The image has no visible pixels above CPM2's alpha threshold of 40.")
    return {"car_id": None, "records_count": len(records), "records": records,
            "engine_source": "cpm2_image_vinyl_engine", "engine_settings": {
                "grid": [grid_w, grid_h], "palette_colors": palette_colors,
                "panel": panel, "alpha_threshold": alpha_threshold,
                "merge_horizontal_runs": merge_horizontal_runs,
                "packedData": packed_data, "record_limit": max_layers}}, out.getvalue()

_XV_IMAGE_PACKED_DATA = 5460722177  # first vinyl packedData from the supplied CarID 152 sample
# Exact iconPosition anchors decoded from the user's original 4-record CarID 152 sample.
_XV_IMAGE_ICON_POSITION_REFERENCES = (
    {"x": 0.02657255530357361, "y": 0.36720356345176697, "z": 1.7150135040283203},
    {"x": 0.02657255530357361, "y": 0.36720356345176697, "z": 1.7150135040283203},
    {"x": -0.14109671115875244, "y": 0.40082666277885437, "z": 1.4429092407226562},
    {"x": -0.3503372073173523, "y": 0.3298828899860382, "z": 1.9573497772216797},
)
_XV_IMAGE_REFERENCE_SCALE = 30.0


def _xv_brighten_vinyl_rgb(rgb):
    """Boost saturation and brightness while retaining the source hue."""
    r, g, b = (max(0, min(255, int(v))) for v in rgb[:3])
    h, sat, val = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    # AI vinyls should use fully vivid, bright layer colors. Keep hue intact;
    # neutral grayscale/white remains neutral because HSV saturation is zero
    # only for grayscale inputs, so avoid tinting those colors.
    if max(r, g, b) - min(r, g, b) <= 8:
        sat = 0.0
    else:
        sat = 1.0
    val = 1.0
    rr, gg, bb = colorsys.hsv_to_rgb(h, min(1.0, sat), min(1.0, val))
    return tuple(max(0, min(255, round(v * 255))) for v in (rr, gg, bb))
_XV_IMAGE_GLYPHS = "○●■□█▄▀▌♤♡◇♧☆¤△▽◁▷◀▶▲▼◆◈◉◎◌◍◐◑◒◓★✦✧✩✪✫✬✭✮✯✰❂❈❉❊♥ღ❥❣❦❧❀✿❁❃❋←→↑↓↖↗↘↙⇐⇒⇑⇓↔↕➜➤➢♪♫♬♩♭♮♯☀☾☽☼☯⚡☘▬▱▮▯✶▣▤▥▦▧▨▩░▒▓▞▚▛▜▟▙▖▗▘▝◻◼◽◾⬖⬗⬘⬙◊─│━┃╱╲╳▄▀▐▏▕"

def _xv_is_unicode_shape_text(value):
    """Accept symbol/geometry glyphs, not ordinary text or control characters.

    Unicode does not expose a universal 'shape' property. This uses Unicode
    symbol categories plus the Box Drawing, Block Elements and Geometric
    Shapes ranges, while excluding letters, digits, whitespace and controls.
    Game font support is a separate runtime compatibility question.
    """
    if not isinstance(value, str) or not value or len(value) > 10:
        return False
    for ch in value:
        cp = ord(ch)
        category = unicodedata.category(ch)
        in_geometry_blocks = (0x2500 <= cp <= 0x25FF) or (0x1F780 <= cp <= 0x1F7FF)
        if category[0] != "S" and not in_geometry_blocks:
            return False
        if category in {"Cs", "Cn", "Cc", "Cf", "Zs", "Zl", "Zp"}:
            return False
    return True

_XV_IMAGE_RECORD_KEYS = {"_fieldCount", "position", "scaleRotation", "iconPosition", "text", "color", "packedData"}


def _xv_unicode_glyph_for_shape(shape):
    """Choose the closest available Unicode primitive from contour geometry.

    This is a geometry-based approximation, not a claim that arbitrary SVG
    paths can be represented exactly by one font glyph.
    """
    bounds = shape.get("bounds") or {}
    w = max(1.0, float(bounds.get("width", 1)))
    h = max(1.0, float(bounds.get("height", 1)))
    aspect = w / h
    area = max(0.0, float(shape.get("area_pixels", 0.0)))
    perimeter = max(0.0, float(shape.get("perimeter_pixels", 0.0)))
    circularity = (4.0 * math.pi * area / (perimeter * perimeter)) if perimeter else 0.0
    points = shape.get("points_pixels") or []
    vertices = len(points)
    fill_ratio = area / max(1.0, w * h)
    solidity = float(shape.get("solidity", 1.0))
    holes = int(shape.get("hole_count", 0) or 0)

    # Closed contours with holes or high circularity map to circle primitives.
    if holes and circularity >= 0.48:
        return "◎" if fill_ratio < 0.72 else "◉"
    if circularity >= 0.84:
        return "●" if fill_ratio >= 0.68 else "○"
    if circularity >= 0.68 and 0.78 <= aspect <= 1.28:
        return "◉" if fill_ratio >= 0.55 else "◎"

    # Strongly elongated regions should use matching horizontal/vertical bars.
    if aspect >= 2.2:
        return "▬" if fill_ratio >= 0.58 else "▱"
    if aspect <= 0.45:
        return "▮" if fill_ratio >= 0.58 else "▯"

    # Polygon class and orientation, based on the simplified contour.
    if vertices == 3:
        ys = [float(point[1]) for point in points]
        return "▲" if ys.index(min(ys)) in (0, 1, 2) and ys.count(min(ys)) == 1 else "▼"
    if vertices == 4:
        if 0.78 <= aspect <= 1.28:
            return "◆" if fill_ratio < 0.66 else "■"
        return "▬" if aspect > 1 else "▮"
    if vertices in (5, 6) and solidity >= 0.90:
        return "◇" if fill_ratio < 0.62 else "◆"

    # Concavity is a useful star-like signal; avoid assigning stars to every
    # noisy irregular outline.
    if vertices >= 7 and solidity < 0.78:
        return "☆" if fill_ratio < 0.58 else "★"
    if circularity >= 0.52:
        return "○" if fill_ratio < 0.62 else "●"
    if solidity < 0.82:
        return "✦" if fill_ratio < 0.55 else "✶"
    return "◆" if fill_ratio < 0.62 else "■"


_XV_MAX_VINYL_TEXT = 10  # CPM1 vinyl text field: never more than 10 characters
_XV_LOGO_MIN_SHAPE_FRACTION = 0.0006   # drop specks smaller than 0.06 % of the logo area
_XV_LOGO_MIN_TEXT_FRACTION = 0.00008   # letters are small; keep them at a lower threshold


def _xv_logo_background_rgb(image_bytes, size):
    """Return the flat background colour of an opaque logo, or None.

    Transparent logos need no removal. For opaque ones the border pixels are
    sampled; if one colour dominates the border it is treated as background.
    """
    from PIL import Image, ImageOps
    import io
    from collections import Counter
    with Image.open(io.BytesIO(image_bytes)) as source:
        rgba = ImageOps.exif_transpose(source).convert("RGBA")
    rgba = rgba.resize((max(2, int(size[0])), max(2, int(size[1]))), Image.Resampling.BILINEAR)
    w, h = rgba.size
    px = rgba.load()
    border = [px[x, y] for x in range(w) for y in (0, h - 1)] + [px[x, y] for y in range(h) for x in (0, w - 1)]
    if sum(1 for p in border if p[3] < 200) > len(border) * 0.25:
        return None  # real transparency: nothing to strip
    counts = Counter((p[0] // 16, p[1] // 16, p[2] // 16) for p in border)
    key, hits = counts.most_common(1)[0]
    if hits < len(border) * 0.6:
        return None
    members = [p for p in border if (p[0] // 16, p[1] // 16, p[2] // 16) == key]
    return tuple(int(sum(p[i] for p in members) / len(members)) for i in range(3))


def _xv_detect_text_like_shapes(shapes, image_w, image_h):
    """Flag shapes that look like letters: small, similar height, sitting on one line.

    Returns a set of ids of the shape dicts that belong to a text-like row.
    Letters are NOT re-typed as characters: the vinyl text field may only hold
    Unicode shapes, so each letter is later approximated by a shape glyph.
    """
    small = [s for s in shapes
             if s["bounds"]["height"] <= image_h * 0.30 and s["bounds"]["width"] <= image_w * 0.30]
    rows = []
    for shape in sorted(small, key=lambda s: s["bounds"]["y"] + s["bounds"]["height"] / 2.0):
        b = shape["bounds"]
        cy, hh = b["y"] + b["height"] / 2.0, float(b["height"])
        for row in rows:
            if abs(row["cy"] - cy) <= 0.6 * max(row["h"], hh) and 0.55 <= hh / max(1.0, row["h"]) <= 1.8:
                row["items"].append(shape)
                n = len(row["items"])
                row["cy"] += (cy - row["cy"]) / n
                row["h"] += (hh - row["h"]) / n
                break
        else:
            rows.append({"cy": cy, "h": hh, "items": [shape]})
    flagged = set()
    for row in rows:
        if len(row["items"]) >= 3:
            flagged.update(id(s) for s in row["items"])
    return flagged


def _xv_shape_solidity(shape):
    try:
        import cv2
        import numpy as np
        pts = np.array(shape.get("points_pixels") or [], dtype=np.int32)
        if len(pts) < 3:
            return 1.0
        hull_area = float(cv2.contourArea(cv2.convexHull(pts)))
        return min(1.0, float(shape.get("area_pixels", 0.0)) / hull_area) if hull_area > 0 else 1.0
    except Exception:
        return 1.0


# ---------------------------------------------------------------------------
# Logo -> vinyl placement.
# Vinyl coordinates follow the CPM2 image engine "center" panel preset that
# this file already ships: the logo fills the square x,y in [-0.5, 0.5]
# (y up), and a vinyl covering 1/18 of that square uses scale 5.0, i.e.
# scale = 90 * (size as a fraction of the logo square). iconPosition mirrors
# position, as in that engine. Tune these constants after an in-game check.
# ---------------------------------------------------------------------------
_XV_LOGO_X_RANGE = (-0.50, 0.50)
_XV_LOGO_Y_RANGE = (-0.50, 0.50)
_XV_LOGO_SCALE_PER_UNIT = 90.0
_XV_LOGO_GLYPH_FILL = 0.80      # a shape glyph covers ~80 % of its font box
_XV_LOGO_TEXT_CAP_HEIGHT = 0.70  # capital letters cover ~70 % of the font box height
_XV_LOGO_TEXT_ADVANCE = 0.60     # average letter width as a fraction of font height
_XV_LOGO_OCR_MIN_CONF = 70.0    # only text the reader is confident about is written as text
_XV_LOGO_Z_STEP = 0.001          # paint order: big shapes under, details on top


def _xv_logo_to_vinyl_xy(cx_norm, cy_norm):
    """Map a point of the logo square (0..1, y down) to vinyl x/y (y up)."""
    x0, x1 = _XV_LOGO_X_RANGE
    y0, y1 = _XV_LOGO_Y_RANGE
    return (round(x0 + cx_norm * (x1 - x0), 6), round(y1 - cy_norm * (y1 - y0), 6))


# A wide Unicode shape library; the game accepts any Unicode shape.
_XV_SHAPE_LIBRARY = {
    "circle": "●", "circle_outline": "○", "ring": "◯", "ring_thick": "◉", "bullseye": "◎",
    "ellipse_h": "⬬", "ellipse_h_outline": "⬭", "ellipse_v": "⬮", "ellipse_v_outline": "⬯",
    "half_left": "◖", "half_right": "◗", "half_top": "◓", "half_bottom": "◒",
    "square": "■", "square_outline": "□", "square_round": "▢", "square_framed": "▣",
    "rect_h": "▬", "rect_h_outline": "▭", "rect_v": "▮", "rect_v_outline": "▯",
    "parallelogram": "▰", "parallelogram_outline": "▱",
    "tri_up": "▲", "tri_down": "▼", "tri_left": "◀", "tri_right": "▶",
    "tri_up_outline": "△", "tri_down_outline": "▽", "tri_left_outline": "◁", "tri_right_outline": "▷",
    "tri_corner_br": "◢", "tri_corner_bl": "◣", "tri_corner_tl": "◤", "tri_corner_tr": "◥",
    "diamond": "◆", "diamond_outline": "◇", "lozenge": "⧫",
    "pentagon": "⬟", "pentagon_outline": "⬠", "hexagon": "⬢", "hexagon_outline": "⬡",
    "octagon": "⯃", "star4": "✦", "star4_outline": "✧", "star5": "★", "star5_outline": "☆",
    "star6": "✶", "star8": "✴", "star_many": "✹", "cross": "✚", "cross_thin": "✛", "x_cross": "✖",
    "heart": "♥", "crescent": "☾", "chevron_right": "❯", "chevron_left": "❮",
    "arc_top": "◠", "arc_bottom": "◡", "line_h": "━", "line_v": "┃", "slash": "╱", "backslash": "╲",
}


def _xv_shape_features(shape):
    import numpy as np
    import cv2
    pts = np.array(shape.get("points_pixels") or [], dtype=np.int32).reshape(-1, 1, 2)
    b = shape["bounds"]
    w, h = max(1.0, float(b["width"])), max(1.0, float(b["height"]))
    area = max(0.0, float(shape.get("area_pixels", 0.0)))
    perim = max(1e-6, float(cv2.arcLength(pts, True))) if len(pts) >= 3 else 1e-6
    f = {"w": w, "h": h, "aspect": w / h, "area": area, "fill": area / (w * h),
         "circ": 4.0 * math.pi * area / (perim * perim), "holes": int(shape.get("hole_count", 0) or 0),
         "vertices": 0, "solidity": 1.0, "spikes": 0, "angle": 0.0, "rot_aspect": w / h,
         "mass_x": 0.5, "mass_y": 0.5, "pts": pts}
    if len(pts) < 3:
        return f
    hull = cv2.convexHull(pts)
    hull_area = float(cv2.contourArea(hull))
    f["solidity"] = min(1.0, area / hull_area) if hull_area > 0 else 1.0
    f["vertices"] = len(cv2.approxPolyDP(pts, 0.035 * perim, True))
    try:
        hidx = cv2.convexHull(pts, returnPoints=False)
        defects = cv2.convexityDefects(pts, hidx) if len(hidx) > 3 else None
        if defects is not None:
            depth_min = 0.08 * max(w, h) * 256
            f["spikes"] = int(sum(1 for d in defects[:, 0] if d[3] > depth_min))
    except Exception:
        pass
    (rcx, rcy), (rw, rh), ang = cv2.minAreaRect(pts)
    if rw < rh:
        rw, rh, ang = rh, rw, ang + 90.0
    f["rot_aspect"] = rw / max(1.0, rh)
    ang = ((ang + 90.0) % 180.0) - 90.0
    f["angle"] = ang
    f["rot_w"], f["rot_h"] = rw, rh
    m = cv2.moments(pts)
    if m["m00"]:
        f["mass_x"] = (m["m10"] / m["m00"] - b["x"]) / w
        f["mass_y"] = (m["m01"] / m["m00"] - b["y"]) / h
    return f


def _xv_pick_logo_glyph(shape):
    """Pick the closest Unicode shape and a rotation for one logo region.

    Returns (glyph, rotation_degrees, size_w_px, size_h_px). Rotation is only
    used for elongated shapes, where a bar/ellipse glyph is turned to match
    the region's real orientation.
    """
    L = _XV_SHAPE_LIBRARY
    f = _xv_shape_features(shape)
    w, h, aspect, fill, circ, holes = f["w"], f["h"], f["aspect"], f["fill"], f["circ"], f["holes"]
    hollow = holes > 0
    v, sol, spikes = f["vertices"], f["solidity"], f["spikes"]

    def out(name, rot=0.0, sw=w, sh=h):
        return L[name], round(rot, 3), sw, sh

    # Rotated long thin shapes (bars, stripes, diagonal strokes).
    if f["rot_aspect"] >= 2.4 and sol >= 0.80 and abs(f["angle"]) >= 8:
        name = "rect_h_outline" if hollow else ("ellipse_h" if circ >= 0.55 else "rect_h")
        return out(name, -f["angle"], f["rot_w"], f["rot_h"])

    if hollow and circ >= 0.45:
        if 0.8 <= aspect <= 1.25:
            return out("ring" if fill < 0.55 else "bullseye" if holes > 1 else "circle_outline")
        return out("ellipse_h_outline" if aspect > 1 else "ellipse_v_outline")
    if circ >= 0.80:
        if 0.85 <= aspect <= 1.18:
            return out("circle")
        return out("ellipse_h" if aspect > 1 else "ellipse_v")
    if spikes >= 3 and sol < 0.75:
        star = {3: "star6", 4: "star4", 5: "star5", 6: "star6"}.get(spikes, "star8" if spikes <= 8 else "star_many")
        if spikes == 4 and fill > 0.45:
            star = "cross"
        if hollow:
            star = {"star4": "star4_outline", "star5": "star5_outline"}.get(star, star)
        return out(star)
    if 0.70 <= circ < 0.80 and sol >= 0.93:
        if 0.4 < f["mass_y"] < 0.6 and aspect >= 1.6:
            return out("half_top" if f["mass_y"] > 0.5 else "half_bottom")
        return out("circle" if 0.85 <= aspect <= 1.18 else ("ellipse_h" if aspect > 1 else "ellipse_v"))
    if sol < 0.70 and circ < 0.45 and 0.7 <= aspect <= 1.4 and fill < 0.55:
        # Concave and curved: crescent / arc / chevron family.
        if f["mass_x"] < 0.42:
            return out("crescent")
        if f["mass_x"] > 0.58:
            return out("chevron_right")
        return out("arc_top" if f["mass_y"] < 0.5 else "arc_bottom")
    if aspect >= 2.4:
        return out("rect_h_outline" if hollow else ("parallelogram" if sol >= 0.9 and fill < 0.75 else "rect_h"))
    if aspect <= 0.42:
        return out("rect_v_outline" if hollow else "rect_v")
    if v == 3:
        mx, my = f["mass_x"], f["mass_y"]
        if fill < 0.62 and abs(mx - 0.5) > 0.08 and abs(my - 0.5) > 0.08:
            corner = ("tri_corner_br" if my > 0.5 else "tri_corner_tr") if mx > 0.5 else \
                     ("tri_corner_bl" if my > 0.5 else "tri_corner_tl")
            return out(corner)
        if abs(my - 0.5) >= abs(mx - 0.5):
            name = "tri_up" if my > 0.5 else "tri_down"
        else:
            name = "tri_left" if mx > 0.5 else "tri_right"
        return out(name + ("_outline" if hollow else ""))
    if v == 4:
        if 0.8 <= aspect <= 1.25:
            if fill < 0.65:
                return out("diamond_outline" if hollow else "diamond")
            return out("square_outline" if hollow else "square")
        if fill < 0.75:
            return out("parallelogram_outline" if hollow else "parallelogram")
        return out(("rect_h" if aspect > 1 else "rect_v") + ("_outline" if hollow else ""))
    if v == 5 and sol >= 0.9:
        return out("pentagon_outline" if hollow else "pentagon")
    if v == 6 and sol >= 0.9:
        return out("hexagon_outline" if hollow else "hexagon")
    if 7 <= v <= 9 and sol >= 0.9:
        return out("octagon")
    if sol < 0.82 and fill > 0.4 and 0.8 <= aspect <= 1.25 and f["mass_y"] < 0.5:
        return out("heart")
    if fill >= 0.85:
        return out(("square" if 0.8 <= aspect <= 1.25 else "rect_h" if aspect > 1 else "rect_v")
                   + ("_outline" if hollow else ""))
    if circ >= 0.6:
        return out("circle_outline" if hollow else "circle")
    return out("diamond_outline" if hollow else ("diamond" if fill < 0.6 else "square_round"))


def _xv_detect_text_rows(entries, image_w, image_h):
    """Group letter-like regions into rows: small, similar height, on one line, >= 2 items."""
    small = [e for e in entries
             if e["shape"]["bounds"]["height"] <= image_h * 0.30 and e["shape"]["bounds"]["width"] <= image_w * 0.25]
    rows = []
    for e in sorted(small, key=lambda e: e["shape"]["bounds"]["y"] + e["shape"]["bounds"]["height"] / 2.0):
        b = e["shape"]["bounds"]
        cy, hh = b["y"] + b["height"] / 2.0, float(b["height"])
        for row in rows:
            if abs(row["cy"] - cy) <= 0.45 * max(row["h"], hh) and 0.5 <= hh / max(1.0, row["h"]) <= 2.0:
                row["items"].append(e)
                n = len(row["items"])
                row["cy"] += (cy - row["cy"]) / n
                row["h"] += (hh - row["h"]) / n
                break
        else:
            rows.append({"cy": cy, "h": hh, "items": [e]})
    result = []
    for row in rows:
        items = sorted(row["items"], key=lambda e: e["shape"]["bounds"]["x"])
        if len(items) < 2:
            continue
        # Split a row where gaps are far larger than letter height (separate words/marks).
        group = [items[0]]
        for prev, cur in zip(items, items[1:]):
            pb, cb = prev["shape"]["bounds"], cur["shape"]["bounds"]
            if cb["x"] - (pb["x"] + pb["width"]) > 2.5 * row["h"]:
                if len(group) >= 2:
                    result.append(group)
                group = []
            group.append(cur)
        if len(group) >= 2:
            result.append(group)
    return result


def _xv_ocr_text(image_bytes, box, size):
    """Read the letters inside box (x0,y0,x1,y1 in the analysed image size).

    Uses Tesseract through pytesseract when installed. Returns '' when OCR is
    unavailable or finds nothing, so the caller can fall back to shapes.
    """
    try:
        import pytesseract
        from PIL import Image, ImageOps
        import io
    except Exception:
        return None
    try:
        with Image.open(io.BytesIO(image_bytes)) as src:
            im = ImageOps.exif_transpose(src).convert("RGBA")
        sx, sy = im.width / float(size[0]), im.height / float(size[1])
        x0, y0, x1, y1 = box
        pad = 0.25 * (y1 - y0)
        crop = im.crop((max(0, int((x0 - pad) * sx)), max(0, int((y0 - pad) * sy)),
                        min(im.width, int((x1 + pad) * sx)), min(im.height, int((y1 + pad) * sy))))
        bg = Image.new("RGBA", crop.size, (255, 255, 255, 255))
        gray = Image.alpha_composite(bg, crop).convert("L")
        if gray.height < 48:
            k = 48.0 / max(1, gray.height)
            gray = gray.resize((max(1, int(gray.width * k)), 48), Image.Resampling.LANCZOS)
        best, best_conf = "", 0.0
        for img in (gray, ImageOps.invert(gray)):
            data = pytesseract.image_to_data(img, config="--psm 7", output_type=pytesseract.Output.DICT)
            words = [(w.strip(), float(c)) for w, c in zip(data["text"], data["conf"]) if w.strip() and float(c) >= 0]
            if not words:
                continue
            t = " ".join("".join(ch for ch in w if ch.isprintable()) for w, _ in words).strip()
            conf = sum(c for _, c in words) / len(words)
            chars = [ch for ch in t if not ch.isspace()]
            alnum_share = sum(ch.isalnum() for ch in chars) / max(1, len(chars))
            if conf >= _XV_LOGO_OCR_MIN_CONF and alnum_share >= 0.8 and sum(ch.isalpha() for ch in chars) >= 2 \
                    and conf > best_conf:
                best, best_conf = t, conf
        return best
    except Exception:
        return None


def _xv_split_text(text, limit):
    """Split text into pieces of at most `limit` characters, on word boundaries when possible."""
    pieces, cur = [], ""
    for word in text.split():
        while len(word) > limit:
            if cur:
                pieces.append(cur); cur = ""
            pieces.append(word[:limit]); word = word[limit:]
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= limit:
            cur += " " + word
        else:
            pieces.append(cur); cur = word
    if cur:
        pieces.append(cur)
    return pieces


def _xv_analyze_logo(image_bytes):
    """Analyse a car logo into placed vinyls.

    Every shape becomes one vinyl with its own position (x, y, z), scale and
    rotation so the vinyls together redraw the logo. Text in the logo is read
    and written as real text (max 10 characters per vinyl).
    """
    result = _XENORA_IMAGE_NS["convert_image_to_candidates"](image_bytes, max_side=512, max_colors=16)
    width, height = int(result["processed_size"]["width"]), int(result["processed_size"]["height"])
    background = _xv_logo_background_rgb(image_bytes, (width, height))

    # Merge near-identical colours (quantisation/anti-alias variants) into one logo colour.
    reps = []
    for layer in sorted(result["layers"], key=lambda l: -int(l.get("visible_pixel_count", 0))):
        color = [int(v) for v in layer["color_rgb"]]
        match = next((r for r in reps if max(abs(color[i] - r[0][i]) for i in range(3)) <= 36), None)
        layer["_rep"] = match if match else (color, layer["color_hex"])
        if not match:
            reps.append(layer["_rep"])
    entries = []
    for layer in result["layers"]:
        color, hexc = layer["_rep"]
        if background is not None and max(abs(color[i] - background[i]) for i in range(3)) <= 40:
            continue
        for shape in layer["shapes"]:
            b = shape["bounds"]
            if background is not None and b["width"] >= width * 0.97 and b["height"] >= height * 0.97 \
                    and max(abs(color[i] - background[i]) for i in range(3)) <= 70:
                continue
            entries.append({"shape": shape, "color": list(color), "hex": hexc})
    if not entries:
        raise ValueError("No logo shapes were detected. Try a logo with clearer contrast.")

    visible_area = float(sum(e["shape"]["area_pixels"] for e in entries)) or 1.0
    entries = [e for e in entries if e["shape"]["area_pixels"] / visible_area >= _XV_LOGO_MIN_TEXT_FRACTION
               and e["shape"]["bounds"]["width"] >= 2 and e["shape"]["bounds"]["height"] >= 2]
    side = float(max(width, height))
    off_x, off_y = (side - width) / 2.0, (side - height) / 2.0
    norm = lambda px: px / side

    # --- Text: read each letter row and write it as text. ---
    vinyls, text_entry_ids, ocr_status, texts_found, text_boxes = [], set(), "not_needed", [], []
    def _bbox(items):
        return (min(e["shape"]["bounds"]["x"] for e in items), min(e["shape"]["bounds"]["y"] for e in items),
                max(e["shape"]["bounds"]["x"] + e["shape"]["bounds"]["width"] for e in items),
                max(e["shape"]["bounds"]["y"] + e["shape"]["bounds"]["height"] for e in items))
    def _inside(b, box, slack):
        return (b["x"] >= box[0] - slack and b["y"] >= box[1] - slack and
                b["x"] + b["width"] <= box[2] + slack and b["y"] + b["height"] <= box[3] + slack)
    rows = sorted(_xv_detect_text_rows(entries, width, height),
                  key=lambda r: -sum(e["shape"]["area_pixels"] for e in r))
    for row in rows:
        if all(id(e) in text_entry_ids for e in row):
            continue
        x0, y0, x1, y1 = _bbox(row)
        if any(not (x1 < bx0 or x0 > bx1 or y1 < by0 or y0 > by1) for bx0, by0, bx1, by1 in text_boxes):
            continue
        row_area = sum(e["shape"]["area_pixels"] for e in row)
        row_ids = {id(e) for e in row}
        if any(id(o) not in row_ids and o["shape"]["area_pixels"] > 3 * row_area
               and _inside({"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0}, (
                   o["shape"]["bounds"]["x"], o["shape"]["bounds"]["y"],
                   o["shape"]["bounds"]["x"] + o["shape"]["bounds"]["width"],
                   o["shape"]["bounds"]["y"] + o["shape"]["bounds"]["height"]), 0)
               for o in entries):
            continue  # fragments sitting inside a big emblem shape are not text
        text = _xv_ocr_text(image_bytes, (x0, y0, x1, y1), (width, height))
        if text is None:
            ocr_status = "unavailable"
            break
        if not text:
            if ocr_status != "unavailable":
                ocr_status = "partial" if ocr_status in ("ok", "partial") else ocr_status
            continue  # nothing readable here: keep these regions as shapes
        if ocr_status == "not_needed":
            ocr_status = "ok"
        slack = 0.15 * (y1 - y0)
        row = [e for e in entries if _inside(e["shape"]["bounds"], (x0, y0, x1, y1), slack)]
        text_boxes.append((x0, y0, x1, y1))
        text_entry_ids.update(id(e) for e in row)
        texts_found.append(text)
        weights = {}
        for e in row:
            weights[e["hex"]] = weights.get(e["hex"], 0.0) + e["shape"]["area_pixels"]
        hexc = max(weights, key=weights.get)
        rgb = next(e["color"] for e in row if e["hex"] == hexc)
        pieces = _xv_split_text(text, _XV_MAX_VINYL_TEXT)
        total = float(sum(len(p) for p in pieces) + max(0, len(pieces) - 1))
        letter_h = float(y1 - y0)
        cursor = 0.0
        for piece in pieces:
            frac0, frac1 = cursor / total, (cursor + len(piece)) / total
            cursor += len(piece) + 1
            px0, px1 = x0 + frac0 * (x1 - x0), x0 + frac1 * (x1 - x0)
            font_h = letter_h / _XV_LOGO_TEXT_CAP_HEIGHT
            natural_w = len(piece) * _XV_LOGO_TEXT_ADVANCE * font_h
            vinyls.append({
                "kind": "text", "text": piece, "color_rgb": rgb, "color_hex": hexc, "order_area": 0.0,
                "center": (norm((px0 + px1) / 2.0 + off_x), norm((y0 + y1) / 2.0 + off_y)),
                "scale": (_XV_LOGO_SCALE_PER_UNIT * norm(font_h) * ((px1 - px0) / max(1.0, natural_w)),
                          _XV_LOGO_SCALE_PER_UNIT * norm(font_h)),
                "rotation": 0.0, "box": (norm(px0 + off_x), norm(y0 + off_y), norm(px1 - px0), norm(letter_h)),
            })

    # --- Shapes: every remaining region becomes one placed shape vinyl. ---
    shapes_kept = []
    for e in entries:
        if id(e) in text_entry_ids:
            continue
        s = e["shape"]
        if s["area_pixels"] / visible_area < _XV_LOGO_MIN_SHAPE_FRACTION or s["bounds"]["width"] < 2 or s["bounds"]["height"] < 2:
            continue
        shapes_kept.append(e)
    shapes_kept.sort(key=lambda e: -e["shape"]["area_pixels"])
    # Drop anti-alias slivers: small pieces of the same colour lying inside a much bigger shape.
    def _bb(e):
        b = e["shape"]["bounds"]
        return (b["x"], b["y"], b["x"] + b["width"], b["y"] + b["height"])
    cleaned = []
    for e in shapes_kept:
        eb = _bb(e)
        if any(o["hex"] == e["hex"] and o["shape"]["area_pixels"] > 12 * e["shape"]["area_pixels"]
               and _inside(e["shape"]["bounds"], _bb(o), 2) for o in cleaned):
            continue
        cleaned.append(e)
    shapes_kept = cleaned
    room = 279 - len(vinyls)
    dropped = max(0, len(shapes_kept) - room)
    shapes_kept = shapes_kept[:max(0, room)]
    for e in shapes_kept:
        s = e["shape"]
        b = s["bounds"]
        glyph, rot, gw, gh = _xv_pick_logo_glyph(s)
        cx = s.get("centroid_pixels") or [b["x"] + b["width"] / 2.0, b["y"] + b["height"] / 2.0]
        if not rot:
            cx = [b["x"] + b["width"] / 2.0, b["y"] + b["height"] / 2.0]
        vinyls.append({
            "kind": "shape", "text": glyph, "color_rgb": e["color"], "color_hex": e["hex"],
            "order_area": float(s["area_pixels"]),
            "center": (norm(cx[0] + off_x), norm(cx[1] + off_y)),
            "scale": (_XV_LOGO_SCALE_PER_UNIT * norm(gw) / _XV_LOGO_GLYPH_FILL,
                      _XV_LOGO_SCALE_PER_UNIT * norm(gh) / _XV_LOGO_GLYPH_FILL),
            "rotation": rot, "box": (norm(b["x"] + off_x), norm(b["y"] + off_y), norm(b["width"]), norm(b["height"])),
            "size_px": (gw, gh),
        })

    # Paint order: biggest shapes first (bottom), small details next, text always on top.
    vinyls.sort(key=lambda v: (v["kind"] == "text", -v["order_area"]))
    for index, v in enumerate(vinyls):
        vx, vy = _xv_logo_to_vinyl_xy(*v["center"])
        v["position"] = {"x": vx, "y": vy, "z": round(index * _XV_LOGO_Z_STEP, 6)}
        v["scaleRotation"] = {"x": round(max(0.05, v["scale"][0]), 6), "y": round(max(0.05, v["scale"][1]), 6),
                              "z": float(v["rotation"])}

    colors = {}
    for v in vinyls:
        colors[v["color_hex"]] = colors.get(v["color_hex"], 0) + 1
    analysis = {
        "logo_size": {"width": width, "height": height},
        "background_removed": None if background is None else "#%02X%02X%02X" % background,
        "colors_found": [{"color": c, "vinyl_count": n} for c, n in sorted(colors.items(), key=lambda kv: -kv[1])],
        "shapes_detected": len(entries),
        "shape_vinyls": sum(1 for v in vinyls if v["kind"] == "shape"),
        "text_vinyls": sum(1 for v in vinyls if v["kind"] == "text"),
        "text_found": texts_found,
        "text_reading": ocr_status,
        "shapes_dropped_over_limit": dropped,
        "glyphs_used": sorted({v["text"] for v in vinyls if v["kind"] == "shape"}),
        "placement": {"x_range": _XV_LOGO_X_RANGE, "y_range": _XV_LOGO_Y_RANGE,
                      "scale_per_unit": _XV_LOGO_SCALE_PER_UNIT},
        "text_limit_per_vinyl": _XV_MAX_VINYL_TEXT,
    }
    return analysis, vinyls


def _xv_build_logo_vinyl_records(image_bytes):
    """Create CPM1 vinyl records for a car logo, each with its own position, scale and rotation."""
    analysis, vinyls = _xv_analyze_logo(image_bytes)
    records = []
    for v in vinyls:
        text = v["text"]
        if not text or len(text) > _XV_MAX_VINYL_TEXT:
            raise ValueError("Vinyl text must be 1-10 characters.")
        r, g, b = [max(0, min(255, int(c))) for c in v["color_rgb"][:3]]
        records.append({
            "_fieldCount": 6,
            "position": dict(v["position"]),
            "scaleRotation": dict(v["scaleRotation"]),
            "iconPosition": dict(v["position"]),
            "text": text,
            "color": (r << 24) | (g << 16) | (b << 8) | 255,
            "packedData": _XV_IMAGE_PACKED_DATA,
        })
    return {"car_id": None, "records_count": len(records), "records": records,
            "record_limit": 279, "representation": "logo_shapes_and_text_placed",
            "text_limit_per_vinyl": _XV_MAX_VINYL_TEXT, "analysis": analysis}, vinyls


def _xv_logo_preview_svg(vinyls, size=640):
    """SVG preview drawn from the vinyl positions/scales/rotations themselves."""
    import html as _h
    x0, x1 = _XV_LOGO_X_RANGE
    y0, y1 = _XV_LOGO_Y_RANGE
    items = []
    for v in vinyls:
        p, s = v["position"], v["scaleRotation"]
        cx = (p["x"] - x0) / (x1 - x0) * size
        cy = (y1 - p["y"]) / (y1 - y0) * size
        fs = s["y"] / _XV_LOGO_SCALE_PER_UNIT * size
        if v["kind"] == "text":
            natural = len(v["text"]) * _XV_LOGO_TEXT_ADVANCE * fs
            want = s["x"] / _XV_LOGO_SCALE_PER_UNIT * size * len(v["text"]) * _XV_LOGO_TEXT_ADVANCE
            sx = want / max(1e-6, natural)
            font = 'font-family="Arial, sans-serif" font-weight="bold"'
        else:
            sx = s["x"] / max(1e-6, s["y"])
            font = ""
        items.append(f'<text transform="translate({cx:.1f} {cy:.1f}) rotate({-s["z"]:.2f}) scale({sx:.4f} 1)" '
                     f'font-size="{fs:.1f}" {font} fill="{v["color_hex"]}" text-anchor="middle" '
                     f'dominant-baseline="central">{_h.escape(v["text"])}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
            f'<rect width="100%" height="100%" fill="#1c1c20"/>' + "".join(items) + "</svg>")


def _xv_build_cpm1_template_records(vector_result, max_records=279):
    """Build one independently controlled CPM1 text vinyl per mosaic tile."""
    max_records = max(1, min(279, int(max_records)))
    tiles = list(vector_result.get("vinyl_tiles") or [])[:max_records]
    if not tiles:
        raise ValueError("The image pipeline did not produce Unicode mosaic tiles.")
    records = []
    for index, tile in enumerate(tiles):
        rgb = tile.get("color_rgb") or [255, 255, 255]
        if not isinstance(rgb, (list, tuple)) or len(rgb) < 3:
            raise ValueError(f"Vinyl tile {index} has no valid RGB colour.")
        r, g, b = [max(0, min(255, int(v))) for v in rgb[:3]]
        rgba_color = (r << 24) | (g << 16) | (b << 8) | 255
        center = tile.get("center_normalized") or [0.5, 0.5]
        cell = tile.get("cell_normalized") or [1.0, 1.0]
        glyph = str(tile.get("glyph") or "■")
        if not glyph or len(glyph) > 10:
            raise ValueError(f"Vinyl tile {index} has invalid Unicode glyph text.")
        position = {"x": float(center[0]), "y": float(center[1]), "z": 0.0}
        scale_rotation = {
            "x": round(max(0.05, _XV_IMAGE_REFERENCE_SCALE * float(cell[0])), 6),
            "y": round(max(0.05, _XV_IMAGE_REFERENCE_SCALE * float(cell[1])), 6),
            "z": float(tile.get("rotation_degrees", 0.0)),
        }
        anchor = _XV_IMAGE_ICON_POSITION_REFERENCES[0]
        icon_position = {axis: float(anchor[axis]) for axis in ("x", "y", "z")}
        record = {"_fieldCount": 6, "position": position, "scaleRotation": scale_rotation,
                  "iconPosition": icon_position, "text": glyph, "color": rgba_color,
                  "packedData": _XV_IMAGE_PACKED_DATA}
        if set(record) != _XV_IMAGE_RECORD_KEYS:
            raise RuntimeError("Generated vinyl record does not match the CPM1 field schema.")
        records.append(record)
    return {"car_id": None, "records_count": len(records), "records": records,
            "record_limit": 279, "representation": "adaptive_unicode_geometric_mosaic",
            "vinyl_grid": vector_result.get("vinyl_grid", {}),
            "glyph_families_used": sorted({str(t.get("glyph_family", "unknown")) for t in tiles}),
            "omitted_from_vinyl_count": max(0, len(vector_result.get("vinyl_tiles", [])) - len(records))}

def _xv_validate_cpm1_records(records, max_records=279):
    """Validate field ranges and round-trip each record through CPM1's decoded layout.

    This proves binary-layout consistency only; it does not prove that the game
    supports a particular Unicode glyph or the provisional packedData value.
    """
    if not isinstance(records, list) or not records:
        raise ValueError("No CPM1 vinyl records to validate.")
    if len(records) > min(279, int(max_records)):
        raise ValueError("CPM1 vinyl export exceeds the 279-record limit.")
    decoder = _XENORA_VINYL_EXPORT_NS["_decode_vinyl_record"]
    for index, record in enumerate(records):
        if not isinstance(record, dict) or set(record) != _XV_IMAGE_RECORD_KEYS:
            raise ValueError(f"Record {index} does not match the CPM1 vinyl field set.")
        if int(record.get("_fieldCount", 0)) != 6:
            raise ValueError(f"Record {index} has an invalid CPM1 field count.")
        text_value = record.get("text")
        if not isinstance(text_value, str) or not text_value:
            raise ValueError(f"Record {index} text must be a non-empty string.")
        if len(text_value) > 10:
            raise ValueError(f"Record {index} text is longer than 10 characters.")
        if any(unicodedata.category(ch) in {"Cc", "Cf", "Cs", "Cn"} for ch in text_value):
            raise ValueError(f"Record {index} text contains control characters.")
        text_bytes = text_value.encode("utf-8", errors="strict")
        raw = bytearray([6])
        for vector_name in ("position", "scaleRotation", "iconPosition"):
            vector = record.get(vector_name)
            if not isinstance(vector, dict) or set(vector) != {"x", "y", "z"}:
                raise ValueError(f"Record {index} has an invalid {vector_name} vector.")
            values = [float(vector[axis]) for axis in ("x", "y", "z")]
            if not all(math.isfinite(value) for value in values):
                raise ValueError(f"Record {index} has a non-finite {vector_name} value.")
            raw.extend(struct.pack("<fff", *values))
        raw.extend(struct.pack("<ii", -(len(text_bytes)) - 1, len(text_value)))
        raw.extend(text_bytes)
        color = int(record["color"])
        packed = int(record["packedData"])
        if not 0 <= color <= 0xFFFFFFFF:
            raise ValueError(f"Record {index} color is outside uint32.")
        if not -(1 << 63) <= packed < (1 << 63):
            raise ValueError(f"Record {index} packedData is outside int64.")
        raw.extend(struct.pack("<Iq", color, packed))
        decoded, end = decoder(bytes(raw), 0)
        if end != len(raw) or decoded.get("text") != text_value or decoded.get("color") != color or decoded.get("packedData") != packed:
            raise ValueError(f"Record {index} failed CPM1 binary round-trip validation.")
    return {"valid": True, "records_checked": len(records), "max_records": 279,
            "validation_scope": "CPM1 field layout, UTF-8 payload, numeric ranges and decoder round-trip",
            "not_verified": ["in-game Unicode font coverage", "visual glyph equivalence", "packedData shape semantics", "server acceptance"]}

def _xv_process_upload(message):
    uid = message.from_user.id; mode = _XENORA_VINYL_PENDING.get(uid)
    name, raw, mime = _xv_file_bytes(message)
    is_image = bool(message.photo) or mime.startswith("image/") or name.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"))
    if is_image and mode == "cpm2_image":
        payload, preview_bytes = _xv_build_cpm2_image_records(raw)
        _XENORA_VINYL_REPLACE_FILE[uid] = payload
        _XENORA_CPM2_ENGINE_PAYLOADS.add(uid)
        preview = _xv_io.BytesIO(preview_bytes); preview.name = "cpm2_image_vinyl_preview.png"
        bot.send_photo(message.chat.id, preview,
            caption=(f"CPM2 image engine preview\n"
                     f"Generated records: {payload['records_count']}/279\n"
                     f"Grid: 18×18 | Palette: 16 colours | Panel: center\n"
                     f"packedData: {payload['engine_settings']['packedData']}\n\n"
                     "Preview only — in-game appearance has not been verified. Send the CPM1 CarID to load/save these records using CPM1."))
        _XENORA_VINYL_PENDING[uid] = "replace_carid"
        records_doc = _xv_io.BytesIO(_xv_json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"))
        records_doc.name = "cpm2_engine_cpm1_vinyl_records.json"
        bot.send_document(message.chat.id, records_doc,
            caption="CPM2-generated records with CPM2 packedData; CPM1 save pipeline will be used.")
        return
    if is_image:
        try:
            # Logo mode: analyse shapes, colours and text-like letters, then build
            # one placed vinyl per shape and real text for letters. No strip slicing.
            cpm_records, tiles = _xv_build_logo_vinyl_records(raw)
            validation = _xv_validate_cpm1_records(cpm_records["records"], max_records=279)
            cpm_records["record_validation"] = validation
            analysis = cpm_records["analysis"]
            _xv_save_sample(uid, name, "logo_vinyl_analysis", raw, {"analysis": analysis, "validation": validation})
            colors_line = ", ".join(c["color"] for c in analysis["colors_found"][:8])
            text_line = ", ".join(analysis["text_found"]) or "-"
            reading_note = {"unavailable": "\nText reader (pytesseract + Tesseract) not installed: letters were kept as shapes.",
                            "partial": "\nSome letters could not be read and were kept as shapes."}.get(analysis["text_reading"], "")
            caption = (f"Logo analysed -> {cpm_records['records_count']} placed vinyl records\n"
                       f"Shapes: {analysis['shape_vinyls']} | Text vinyls: {analysis['text_vinyls']} ({text_line}) | "
                       f"Colours: {len(analysis['colors_found'])}{reading_note}\n"
                       f"{colors_line}\n"
                       f"Vinyl text limit: {_XV_MAX_VINYL_TEXT} characters")
            svg = _xv_io.BytesIO(_xv_logo_preview_svg(tiles).encode("utf-8")); svg.name = "logo_vinyl_preview.svg"
            bot.send_document(message.chat.id, svg, caption=caption)
            _xv_send_json(message.chat.id, "xenora_cpm1_vinyl_records.json", cpm_records,
                          "CPM1 vinyl data: each vinyl has its own position, scale and rotation so together they redraw the logo. In-game and packedData still need a real-game check.")
        finally:
            _XENORA_VINYL_PENDING.pop(uid, None)
        return
    if mode not in ("decode", "analyze", "byteaudit", "compare_first", "compare_second"):
        bot.reply_to(message, "Use the Image → Vector button for images, or choose a sample analysis tool first."); return
    decoded = _XENORA_BINARY_NS["decode_file"](raw, name)
    _xv_save_sample(uid, name, "decoded_vinyl", raw, {"format_status": decoded.get("format_status"), "record_count": decoded.get("records_extracted"), "header_hex": decoded.get("header_hex")})
    if mode == "compare_first":
        _XENORA_VINYL_FIRST[uid] = decoded; _XENORA_VINYL_PENDING[uid] = "compare_second"
        bot.reply_to(message, "Baseline saved. Now upload the changed sample."); return
    if mode == "compare_second":
        first = _XENORA_VINYL_FIRST.pop(uid, None)
        if first is None: raise ValueError("Baseline sample missing. Start comparison again.")
        report = _XENORA_ANALYZER_NS["controlled_pair_report"](first, decoded, _XENORA_VINYL_LABEL.get(uid, "unspecified"))
        _xv_send_json(message.chat.id, "xenora_vinyl_comparison.json", report)
    elif mode == "analyze":
        _xv_send_json(message.chat.id, "xenora_vinyl_analysis.json", _XENORA_ANALYZER_NS["analyze"](decoded))
    elif mode == "byteaudit":
        _xv_send_json(message.chat.id, "xenora_byte_offset_audit.json", _XENORA_ANALYZER_NS["byte_offset_profile"](decoded))
    else:
        _xv_send_json(message.chat.id, "xenora_decoded_vinyl.json", decoded)
        report = _XENORA_BINARY_NS["export_report"](decoded)
        doc = _xv_io.BytesIO(report.encode("utf-8")); doc.name = "xenora_decode_report.txt"
        bot.send_document(message.chat.id, doc)
        if decoded.get("warning"): bot.send_message(message.chat.id, str(decoded["warning"])[:800])
    _XENORA_VINYL_PENDING.pop(uid, None)

def _xv_process_car_id(message, mode):
    raw_id = (message.text or "").strip()
    if not raw_id.isdigit(): bot.reply_to(message, "CarID must be numeric. Send it again, or /vinyllab_cancel."); return
    token, err = _xv_cpm1_auth(message.chat.id)
    if err: bot.reply_to(message, "❌ " + err); _XENORA_VINYL_PENDING.pop(message.chat.id, None); return
    cars = cpm1_get_cars(token)
    if cars is None: bot.reply_to(message, "❌ CPM1 garage request failed."); return
    wanted = str(int(raw_id)); car = next((c for c in cars if isinstance(c, dict) and str(c.get("CarID", c.get("carID", c.get("carId", "")))) == wanted), None)
    if car is None: bot.reply_to(message, "CarID not found in your CPM1 garage."); _XENORA_VINYL_PENDING.pop(message.chat.id, None); return
    if mode == "car_export":
        records = _XENORA_VINYL_EXPORT_NS["collect_vinyl_records"](car)
        _xv_send_json(message.chat.id, f"cpm_car_{wanted}_vinyl_records.json", {"car_id": int(wanted), "records_count": len(records), "records": records},
                      f"CPM1 vinyl export: {len(records)} body/window records. Unknown packedData remains unclassified.")
    else:
        report = _XENORA_SHAPE_EXPORT_NS["collect_shape_ids"](car); report["car_id"] = int(wanted)
        _xv_send_json(message.chat.id, f"cpm_car_{wanted}_shape_ids.json", report,
                      f"Shape report: Body {report['counts']['body']} | Window {report['counts']['window']}. Explicit IDs are only labelled verified when exposed by the API.")
    _XENORA_VINYL_PENDING.pop(message.chat.id, None)

@bot.message_handler(commands=["vinyllab"])
def xenora_vinyl_lab_command(message):
    chat_id = message.chat.id
    if is_banned(chat_id): return
    if not user_sessions.get(chat_id, {}).get("logged_in") or user_sessions.get(chat_id, {}).get("version") != "1":
        bot.reply_to(message, "Login to CPM1 first, then open /vinyllab."); return
    _xv_show_lab(chat_id)

@bot.message_handler(commands=["vinyllab_cancel"])
def xenora_vinyl_lab_cancel(message):
    chat_id = message.chat.id
    _XENORA_VINYL_PENDING.pop(chat_id, None)
    _XENORA_VINYL_FIRST.pop(chat_id, None)
    _XENORA_VINYL_REPLACE_FILE.pop(chat_id, None)
    _XENORA_CPM2_ENGINE_PAYLOADS.discard(chat_id)
    bot.reply_to(message, "Vinyl Lab operation cancelled.")

def _xv_audit_encrypted_car_payload(encrypted_payload, uid):
    """Decrypt our just-built Chrome payload locally and inspect outer field 12."""
    result = {"decoded": False, "outer_field_count": None, "field_ids": [],
              "vinyl_field_present": False, "vinyl_record_count": None,
              "vinyl_wire_sha256": None, "error": None}
    try:
        prefix = "__ver1__"
        if not isinstance(encrypted_payload, str) or not encrypted_payload.startswith(prefix):
            raise ValueError("unexpected encrypted payload prefix")
        encrypted = base64.b64decode(encrypted_payload[len(prefix):], validate=True)
        packed = xor_bytes(encrypted, make_xor_key(uid))
        memorypack = brotli.decompress(packed)
        if len(memorypack) < 4:
            raise ValueError("outer MemoryPack payload is too short")
        field_count = struct.unpack_from("<i", memorypack, 0)[0]
        if field_count < 0 or field_count > 1000:
            raise ValueError("invalid outer field count")
        offset = 4
        result["outer_field_count"] = field_count
        for _ in range(field_count):
            if offset + 2 > len(memorypack):
                raise ValueError("truncated outer field id")
            field_id = struct.unpack_from("<h", memorypack, offset)[0]
            offset += 2
            if offset + 4 > len(memorypack):
                raise ValueError("truncated outer field string")
            marker = struct.unpack_from("<i", memorypack, offset)[0]
            offset += 4
            if marker == 0:
                value = ""
            elif marker < -1:
                byte_len = -marker - 1
                if offset + 4 > len(memorypack):
                    raise ValueError("truncated outer string length")
                declared = struct.unpack_from("<i", memorypack, offset)[0]
                offset += 4
                if declared != byte_len:
                    raise ValueError("outer string length mismatch")
                if offset + byte_len > len(memorypack):
                    raise ValueError("outer string exceeds payload")
                value = memorypack[offset:offset + byte_len].decode("utf-8")
                offset += byte_len
            else:
                byte_len = marker
                if offset + byte_len > len(memorypack):
                    raise ValueError("outer string exceeds payload")
                value = memorypack[offset:offset + byte_len].decode("utf-8")
                offset += byte_len
            result["field_ids"].append(field_id)
            if field_id == 12:
                result["vinyl_field_present"] = True
                result["vinyl_wire_sha256"] = hashlib.sha256(value.encode("ascii", errors="ignore")).hexdigest()[:16]
                records, meta = _XENORA_VINYL_EXPORT_NS["_decode_body_field"](value)
                result["vinyl_record_count"] = len(records)
                result["vinyl_outer_field_count"] = meta.get("field_count")
                result["vinyl_block_car_id"] = meta.get("car_id_in_vinyl_field")
        result["decoded"] = True
        result["trailing_outer_bytes"] = len(memorypack) - offset
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {str(exc)[:140]}"
    return result


def _xv_save_car_with_chrome_encoder(token, car, uid, retries=2, expected_vinyl_wire_sha256=None):
    """Save via the same no-normalizer encoder used by the existing Chrome workflow."""
    try:
        # Match the established Chrome preset save path exactly:
        # decode the server's compressed vectors/floats, sanitize the decoded
        # car, then encode with cpm1_encode_car_to_memorypack. Do NOT run the
        # physics normalizer here; that is a different save path and has not
        # been shown to preserve the server's vinyl field semantics.
        chrome_decoded = cpm1_chrome_decode_numeric_fields(json.loads(json.dumps(car)))
        chrome_clean = cpm1_sanitize_car_for_encoding(chrome_decoded)
        expected_vinyls = car.get("Vynils", {}) if isinstance(car, dict) else {}
        expected_count = len(expected_vinyls.get("allVynils", [])) if isinstance(expected_vinyls, dict) else -1
        encoded_vinyls = chrome_clean.get("Vynils", {}) if isinstance(chrome_clean, dict) else {}
        encoded_count = len(encoded_vinyls.get("allVynils", [])) if isinstance(encoded_vinyls, dict) else -1
        if encoded_count != expected_count:
            return {"success": False, "error": f"chrome_encoder_changed_vinyl_count:{expected_count}->{encoded_count}; no save sent"}
        encrypted = cpm1_chrome_encrypt_without_normalizer(car, uid)
    except Exception as exc:
        return {"success": False, "error": f"chrome_protocol_encode:{str(exc)[:140]}"}

    payload_audit = _xv_audit_encrypted_car_payload(encrypted, uid)
    payload_audit["encoder_path"] = "cpm1_chrome_encrypt_without_normalizer (established Chrome save path)"
    payload_audit["physics_normalizer_used"] = False
    if not payload_audit.get("decoded") or payload_audit.get("vinyl_record_count") != expected_count:
        return {"success": False, "error": "outgoing_payload_audit_failed:" + str(payload_audit.get("error") or payload_audit.get("vinyl_record_count"))}
    if expected_vinyl_wire_sha256 and payload_audit.get("vinyl_wire_sha256") != expected_vinyl_wire_sha256:
        return {"success": False, "error": (
            "outgoing_vinyl_wire_mismatch:no save sent; expected="
            + str(expected_vinyl_wire_sha256) + "; encoded="
            + str(payload_audit.get("vinyl_wire_sha256"))
        )}
    if payload_audit.get("vinyl_block_car_id") not in (None, int(car.get("CarID", 0) or 0)):
        return {"success": False, "error": "outgoing_vinyl_car_id_mismatch:no save sent"}
    headers = cpm1_ios_headers(token)
    last = {"success": False, "error": "max_retries"}
    for attempt in range(1, retries + 1):
        try:
            # Same isolated session, endpoint, headers, and {"data": ...}
            # request body used by cpm1_chrome_save_isolated.
            resp = _cpm1_chrome_get_session().post(
                CPM_CARS_SAVE_URL, json={"data": encrypted}, headers=headers, timeout=20
            )
            if resp.status_code < 300:
                return {"success": True, "status": resp.status_code, "data": str(resp.text)[:1000], "payload_audit": payload_audit}
            if resp.status_code in (401, 403):
                return {"success": False, "auth": True, "status": resp.status_code,
                        "error": f"HTTP {resp.status_code}"}
            last = {"success": False, "status": resp.status_code,
                    "error": f"HTTP {resp.status_code}"}
        except Exception as exc:
            last = {"success": False, "error": str(exc)[:120]}
        if attempt < retries:
            time.sleep(0.5)
    return last


def _xv_vinyl_wire_for_block(block):
    raw = cpm1_encode_field_value_binary("Vynils", block)
    return base64.b64encode(brotli.compress(raw, quality=4)).decode("ascii"), raw


def _xv_find_isolated_car(token, car_id):
    fetched = cpm1_chrome_fetch_isolated(token)
    if not fetched.get("success"):
        raise RuntimeError("Could not fetch garage through the isolated Chrome session: " + str(fetched.get("error", "unknown"))[:140])
    for item in fetched.get("cars", []):
        if isinstance(item, dict):
            try:
                if int(item.get("CarID", item.get("carID", item.get("carId")))) == int(car_id):
                    return item
            except Exception:
                pass
    raise ValueError(f"CarID {car_id} was not found in the current garage.")


def _xv_read_vinyl_wire(token, car_id, attempts=5):
    last = "target car was not returned"
    for attempt in range(1, attempts + 1):
        if attempt > 1:
            time.sleep(1.0)
        try:
            car = _xv_find_isolated_car(token, car_id)
            value = car.get("Vynils", car.get("vynils"))
            records, meta = _XENORA_VINYL_EXPORT_NS["_decode_body_field"](value)
            return value, records, meta, None
        except Exception as exc:
            last = f"{type(exc).__name__}: {str(exc)[:130]}"
    return None, None, None, last


def _xv_run_single_vinyl_save_test(chat_id, car_id):
    """Back up, flip one color bit, verify field-12 persistence, then restore."""
    token, err = _xv_cpm1_auth(chat_id)
    if err:
        raise RuntimeError(err)
    uid = user_sessions.get(chat_id, {}).get("web_uid")
    if not uid:
        raise RuntimeError("Your CPM1 session is missing its UID. Please log in again.")

    source_car = _xv_find_isolated_car(token, car_id)
    original_wire = source_car.get("Vynils", source_car.get("vynils"))
    if original_wire in (None, "", []):
        raise ValueError("This car has no existing Vynils block; no save request was sent.")
    original_records, original_meta = _XENORA_VINYL_EXPORT_NS["_decode_body_field"](original_wire)
    if not original_records:
        raise ValueError("The existing Vynils block has no records; no save request was sent.")
    field_count = int(original_meta.get("field_count", 2) or 2)
    if field_count < 2 or int(original_meta.get("unparsed_trailing_bytes", 0) or 0):
        raise ValueError("The original Vynils block has unsupported fields/trailing bytes; no save request was sent.")
    block_car_id = original_meta.get("car_id_in_vinyl_field")
    if block_car_id is not None and int(block_car_id) != int(car_id):
        raise ValueError(f"Vinyl block CarID {block_car_id} does not match selected CarID {car_id}; no save request was sent.")

    original_block = {
        "_fieldCount": field_count,
        "allVynils": deepcopy(original_records),
        "CarID": int(block_car_id if block_car_id is not None else car_id),
    }
    backup = {
        "kind": "CPM1 original Vynils backup",
        "car_id": int(car_id),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "original_wire_base64_brotli": original_wire if isinstance(original_wire, str) else None,
        "original_decoded_block": original_block,
        "original_record_count": len(original_records),
    }
    backup_path = os.path.join(os.getcwd(), f"xv_vinyl_backup_car_{int(car_id)}_{int(chat_id)}.json")
    # Never overwrite an earlier recovery file.
    if os.path.exists(backup_path):
        raise RuntimeError("A previous backup already exists at this location. Preserve it first; no save request was sent.")
    with open(backup_path, "w", encoding="utf-8") as fh:
        json.dump(backup, fh, ensure_ascii=False, indent=2)
    # Deliver the recovery copy BEFORE any write request is sent.
    with open(backup_path, "rb") as backup_file:
        bot.send_document(chat_id, backup_file,
                          caption=f"🔐 Original Vynils backup — CarID {car_id}. Keep this file until the test is resolved.")

    test_records = deepcopy(original_records)
    original_color = int(test_records[0].get("color", 0)) & 0xFFFFFFFF
    test_color = original_color ^ 0x00000001
    test_records[0]["color"] = test_color
    test_block = {"_fieldCount": field_count, "allVynils": test_records, "CarID": original_block["CarID"]}
    test_wire, test_raw = _xv_vinyl_wire_for_block(test_block)
    test_car = deepcopy(source_car)
    test_car["Vynils"] = test_block
    test_car["CarID"] = int(car_id)

    saved = _xv_save_car_with_chrome_encoder(
        token, test_car, uid, retries=1,
        expected_vinyl_wire_sha256=hashlib.sha256(test_wire.encode("ascii")).hexdigest()[:16]
    )
    # Always read back even if POST timed out or returned an error: the server
    # may have committed before the client lost the response.
    observed_wire, observed_records, observed_meta, read_error = _xv_read_vinyl_wire(token, car_id)
    test_seen = False
    original_seen = False
    if observed_records is not None and len(observed_records) == len(original_records):
        test_seen = (int(observed_records[0].get("color", -1)) & 0xFFFFFFFF) == test_color
        original_seen = (int(observed_records[0].get("color", -1)) & 0xFFFFFFFF) == original_color

    # Always write the original block back after the diagnostic read, even if
    # the test change was not observed. This makes the test self-restoring.
    restore_car = deepcopy(source_car)
    restore_car["Vynils"] = original_block
    restore_car["CarID"] = int(car_id)
    restore_save = _xv_save_car_with_chrome_encoder(
        token, restore_car, uid, retries=2,
        expected_vinyl_wire_sha256=hashlib.sha256(
            _xv_vinyl_wire_for_block(original_block)[0].encode("ascii")
        ).hexdigest()[:16]
    )
    restored_wire, restored_records, restored_meta, restore_error = _xv_read_vinyl_wire(token, car_id)
    if restored_records is not None:
        try:
            restored_raw = cpm1_encode_field_value_binary("Vynils", {
                "_fieldCount": int(restored_meta.get("field_count", field_count) or field_count),
                "allVynils": restored_records,
                "CarID": int(restored_meta.get("car_id_in_vinyl_field", car_id) or car_id),
            })
            original_raw = cpm1_encode_field_value_binary("Vynils", original_block)
            restore_ok = restored_raw == original_raw
        except Exception:
            restore_ok = False
    else:
        restore_ok = False
    restore_status = "verified" if restore_ok else (
        "FAILED — keep the backup JSON; automatic restoration could not be verified. "
        f"restore POST={restore_save.get('status', restore_save.get('error', 'unknown'))}; readback={restore_error or 'content mismatch'}"
    )

    return {
        "backup_path": backup_path,
        "record_count": len(original_records),
        "test_post": saved,
        "test_seen": test_seen,
        "original_seen": original_seen,
        "read_error": read_error,
        "restore_status": restore_status,
        "test_wire_sha256": hashlib.sha256(test_wire.encode("ascii")).hexdigest()[:16],
        "original_wire_sha256": hashlib.sha256((original_wire if isinstance(original_wire, str) else "").encode("ascii")).hexdigest()[:16],
    }


def _xv_encrypt_car_with_zip_source_encoder(car, firebase_uid):
    """Use the ZIP's cpm1_encrypt_car_for_save path and exact field IDs 1–13."""
    normalized = cpm1_normalize_car_physics(json.loads(json.dumps(car)))
    clean = cpm1_sanitize_car_for_encoding(normalized)
    key = make_xor_key(firebase_uid)
    memorypack = cpm1_encode_car_to_memorypack(clean)
    compressed = brotli.compress(memorypack, quality=4)
    encrypted = xor_bytes(compressed, key)
    return "__ver1__" + base64.b64encode(encrypted).decode("ascii")


def _xv_save_car_with_zip_source_workflow(token, car, firebase_uid, retries=3):
    """Save through the ZIP's normalizer + 13-field encoder + car-save request."""
    try:
        expected = car.get("Vynils", {}) if isinstance(car, dict) else {}
        expected_records = expected.get("allVynils", []) if isinstance(expected, dict) else []
        prepared_clean = cpm1_sanitize_car_for_encoding(
            cpm1_normalize_car_physics(json.loads(json.dumps(car)))
        )
        clean_records = prepared_clean.get("Vynils", {}).get("allVynils", []) if isinstance(prepared_clean.get("Vynils"), dict) else []
        if len(clean_records) != len(expected_records):
            return {"success": False, "error": f"source_encoder_changed_vinyl_count:{len(expected_records)}->{len(clean_records)}; no save sent"}
        encrypted = _xv_encrypt_car_with_zip_source_encoder(car, firebase_uid)
    except Exception as exc:
        return {"success": False, "error": f"source_encoder:{type(exc).__name__}:{str(exc)[:140]}"}

    audit = _xv_audit_encrypted_car_payload(encrypted, firebase_uid)
    audit["encoder_path"] = "ZIP cpm1_encrypt_car_for_save (normalizer + CPM_FIELD_NAMES 1-13)"
    audit["physics_normalizer_used"] = True
    audit["xor_key_source"] = "firebase_uid"
    if not audit.get("decoded"):
        return {"success": False, "error": "source_encoder_payload_audit_failed:" + str(audit.get("error") or "decode failed"), "payload_audit": audit}
    if audit.get("vinyl_record_count") != len(expected_records):
        return {"success": False, "error": f"source_encoder_vinyl_count_mismatch:{audit.get('vinyl_record_count')} != {len(expected_records)}", "payload_audit": audit}
    if audit.get("vinyl_block_car_id") not in (None, int(car.get("CarID", 0) or 0)):
        return {"success": False, "error": "source_encoder_vinyl_carid_mismatch", "payload_audit": audit}

    headers = cpm1_ios_headers(token)
    last = {"success": False, "error": "max_retries"}
    for attempt in range(1, retries + 1):
        try:
            response = _bulk_http_session.post(
                CPM_CARS_SAVE_URL, json={"data": encrypted}, headers=headers, timeout=30
            )
            body = (response.text or "").strip()
            if response.status_code < 300:
                # Mirror the ZIP source's response interpretation. Even when the
                # API says accepted, only the later vinyl read-back proves commit.
                try:
                    result_body = response.json() if body else {}
                except Exception:
                    result_body = body
                explicit_result = False
                accepted = True
                if isinstance(result_body, dict):
                    for result_key in ("result", "ok", "success"):
                        if result_key in result_body:
                            explicit_result = True
                            try:
                                accepted = bool(nuker._ok(result_body))
                            except Exception:
                                accepted = str(result_body.get(result_key)).strip().lower() in ("1", "true", "ok", "success")
                            break
                    if not explicit_result and result_body.get("error"):
                        explicit_result, accepted = True, False
                elif str(result_body).strip().lower() in ("0", "false", "failed", "error"):
                    explicit_result, accepted = True, False
                elif str(result_body).strip().lower() in ("1", "true", "ok", "success"):
                    explicit_result, accepted = True, True
                if accepted:
                    return {"success": True, "status": response.status_code, "data": body, "payload_audit": audit}
                last = {"success": False, "status": response.status_code,
                        "error": "API rejected save: " + str(body)[:160], "data": body, "payload_audit": audit}
            elif response.status_code in (401, 403):
                return {"success": False, "auth": True, "status": response.status_code, "error": f"HTTP {response.status_code}"}
            elif response.status_code >= 300:
                last = {"success": False, "status": response.status_code, "error": f"HTTP {response.status_code}", "payload_audit": audit}
        except Exception as exc:
            last = {"success": False, "error": f"{type(exc).__name__}:{str(exc)[:120]}", "payload_audit": audit}
        if attempt < retries:
            time.sleep(0.5 * attempt)
    return last


def _xv_copy_body_vinyl_only(src_car, tgt_car):
    """Apply the ZIP copy-helper pattern, but replace body Vynils only.

    Unlike the ZIP's broad _copy_vinyl_fields(), this intentionally leaves the
    target's WindowVinyls and vectors untouched. Target identity is retained.
    """
    from copy import deepcopy
    out = deepcopy(tgt_car) if isinstance(tgt_car, dict) else {}
    if not isinstance(src_car, dict):
        return out
    source_vinyls = src_car.get("Vynils", src_car.get("vynils"))
    if source_vinyls is None:
        raise ValueError("Uploaded source does not contain a Vynils block.")
    out["Vynils"] = deepcopy(source_vinyls)
    # Avoid serializing two competing aliases for the same CPM1 field.
    out.pop("vynils", None)
    if "CarID" in (tgt_car or {}):
        out["CarID"] = tgt_car["CarID"]
    elif "carID" in (tgt_car or {}):
        out["CarID"] = tgt_car["carID"]
    return out


def _xv_import_generated_vinyl_records(chat_id, car_id):
    """Replace only CPM1 body Vynils (field 12), preserving WindowVinyls."""
    payload = _XENORA_VINYL_REPLACE_FILE.get(chat_id)
    if not isinstance(payload, dict):
        raise ValueError("No uploaded vinyl JSON is waiting. Tap Replace Car Vinyl again.")
    records = payload.get("records")
    if not isinstance(records, list) or not records:
        raise ValueError("JSON must contain a non-empty 'records' array.")
    if len(records) > 279:
        raise ValueError(f"This file has {len(records)} records; the maximum is 279.")

    imported = []
    for index, source in enumerate(records):
        if not isinstance(source, dict):
            source = {}

        # Only the requested limits remain: max 279 records and fieldCount == 6.
        # Only the vinyl text field is capped (10 characters). Do not impose
        # Unicode, engine-specific, vector-shape,
        # finite-number, color-range, or packedData-range restrictions.
        def vec(name):
            value = source.get(name) or {}
            if not isinstance(value, dict):
                value = {}
            return {axis: float(value.get(axis, 0) or 0) for axis in ("x", "y", "z")}

        field_count = int(source.get("_fieldCount", 0) or 0)
        if field_count != 6:
            raise ValueError(f"Record {index} has an invalid CPM1 field count.")

        if len(str(source.get("text", "") or "")) > 10:
            raise ValueError(f"Record {index} text is longer than the 10-character vinyl limit.")

        imported.append({
            "_fieldCount": field_count,
            "position": vec("position"),
            "scaleRotation": vec("scaleRotation"),
            "iconPosition": vec("iconPosition"),
            "text": str(source.get("text", "") or ""),
            "color": int(source.get("color", 0) or 0),
            "packedData": int(source.get("packedData", 0) or 0),
        })

    token, err = _xv_cpm1_auth(chat_id)
    if err:
        raise RuntimeError(err)
    session = user_sessions.get(chat_id, {})
    uid = session.get("web_uid")
    if not uid:
        raise RuntimeError("Your CPM1 session is missing its UID. Please log in again.")
    # Follow the ZIP's copy workflow: fetch the complete target garage through
    # cpm1_fetch_cars_v2, keep the target car shell, and inject only body Vynils.
    fetched = cpm1_fetch_cars_v2(token)
    if not fetched.get("success"):
        raise RuntimeError("Could not fetch the current garage: " + str(fetched.get("error", "unknown"))[:140])
    existing_cars = fetched.get("cars", [])
    target_raw = None
    for car in existing_cars:
        if not isinstance(car, dict):
            continue
        try:
            if int(car.get("CarID", car.get("carID", car.get("carId")))) == int(car_id):
                target_raw = car
                break
        except Exception:
            continue
    if target_raw is None:
        raise ValueError(f"CarID {car_id} was not found in the fetched garage. No save was sent.")

    # Decode every numeric field named by the ZIP schema for a complete audit,
    # but keep the original server representation for the save. This matches
    # cpm1_prepare_car/cpm1_sanitize_car_for_encoding: raw base64 arrays remain
    # byte-for-byte intact unless the source's legacy-tint repair explicitly
    # recognizes a known old preset. WindowVinyls is also retained unchanged.
    _decoded_source_audit = _xv_decode_all_source_car_fields(target_raw)
    _source_array_counts = {
        name: len(_decoded_source_audit.get(name, []))
        for name in ("vectors", "floats", "gears", "typeToInstall", "BoughtParts", "fsoData", "installedPoliceLights")
        if isinstance(_decoded_source_audit.get(name), list)
    }
    target = json.loads(json.dumps(target_raw))
    _original_vinyl_value = target_raw.get("Vynils", target_raw.get("vynils"))
    if _original_vinyl_value in (None, "", []):
        raise ValueError(f"CarID {car_id} has no existing CPM1 Vynils block to use as a schema template. No save was sent.")
    try:
        _original_records, _original_meta = _XENORA_VINYL_EXPORT_NS["_decode_body_field"](_original_vinyl_value)
    except Exception as _original_exc:
        raise ValueError(f"Could not decode the target's original Vynils block: {str(_original_exc)[:140]}. No save was sent.")
    _original_vinyl_count = len(_original_records)
    _original_vinyl_sha = (
        hashlib.sha256(_original_vinyl_value.encode("ascii", errors="ignore")).hexdigest()[:16]
        if isinstance(_original_vinyl_value, str) else None
    )
    _source_field_count = int(_original_meta.get("field_count", 2) or 2)
    if _source_field_count < 2:
        raise ValueError(f"Target Vynils block has unsupported field count {_source_field_count}. No save was sent.")
    _opaque_trailing = int(_original_meta.get("unparsed_trailing_bytes", 0) or 0)
    if _opaque_trailing:
        raise ValueError(f"Target Vynils block has {_opaque_trailing} unparsed trailing bytes; refusing to discard unknown data.")
    _source_block_car_id = _original_meta.get("car_id_in_vinyl_field")
    if _source_block_car_id is not None and int(_source_block_car_id) != int(car_id):
        raise ValueError(f"Target CarID {car_id} disagrees with embedded Vynils CarID {_source_block_car_id}; no save sent.")

    # Build the uploaded source vinyl block, then apply the ZIP copy helper's
    # target-shell merge pattern. Only body Vynils is copied; target window
    # vinyls, vectors, and every other car field remain from the target shell.
    uploaded_source_car = {
        "CarID": int(car_id),
        "Vynils": {
            "_fieldCount": _source_field_count,
            "allVynils": imported,
            "CarID": int(car_id),
        },
    }
    target = _xv_copy_body_vinyl_only(uploaded_source_car, target)
    target["CarID"] = int(car_id)
    payload["car_id"] = int(car_id)
    payload["CarID"] = int(car_id)

    # The ZIP copy function resolves the player's CPM ID, prepares the complete
    # target car, updates carIDnStatus, then saves through its normalizer + 13-field encoder.
    session = user_sessions.get(chat_id, {})
    email = session.get("email")
    record = {}
    try:
        if uid and email:
            record = nuker.get_record(uid, email) or {}
    except Exception:
        record = {}
    cpm_id = cpm1_resolve_cpm_id(record)
    prepared_car = cpm1_prepare_car(target, cpm_id)
    prepared_vinyls = prepared_car.get("Vynils", {})
    expected_records = prepared_vinyls.get("allVynils", []) if isinstance(prepared_vinyls, dict) else []
    if len(expected_records) != len(imported):
        raise RuntimeError(f"ZIP preparation changed vinyl count {len(imported)}->{len(expected_records)}; no save sent.")

    merged_for_status = cpm1_merge_cars_by_id(existing_cars, [prepared_car])
    status_entries = cpm1_build_car_entries(merged_for_status, cpm_id)
    # web_uid is the bot's integer account key, NOT the Firebase UID expected
    # by the ZIP's carIDnStatus writer (_send slices fuid[:8]).
    token_data = nuker.get_token_data(uid) or {}
    firebase_uid = token_data.get("firebase_uid") or session.get("firebase_uid")
    # CPM car encryption derives its XOR key from the Firebase UID. The bot's
    # integer web_uid is only a local account/cache key and MUST NOT be used
    # for the car payload (the local self-audit would otherwise pass with the
    # same incorrect key on both encrypt and decrypt).
    if not isinstance(firebase_uid, str) or not firebase_uid.strip():
        raise RuntimeError("Firebase UID is unavailable. No car-save request was sent; please log in again.")

    status_result = cpm1_save_car_status(token, firebase_uid, status_entries)
    status_warning = None if status_result.get("success") else str(status_result.get("message", "status update not confirmed"))[:120]

    # Match the ZIP's copy_car_vinyl_single(): encrypt using the target login's
    # Firebase UID, not the bot's integer web_uid.
    saved = _xv_save_car_with_zip_source_workflow(token, prepared_car, firebase_uid, retries=3)
    if not saved.get("success") and saved.get("auth"):
        token, err = _xv_cpm1_auth(chat_id)
        if not err:
            status_result = cpm1_save_car_status(token, firebase_uid, status_entries)
            saved = _xv_save_car_with_zip_source_workflow(token, prepared_car, firebase_uid, retries=3)
    if not saved.get("success"):
        raise RuntimeError("ZIP-source CPM1 save failed: " + str(saved.get("error", "unknown"))[:160])

    # Use the same bulk garage fetch/session as the ZIP's save function for
    # read-after-write verification. A 200 response alone is not success.
    last_detail = "The garage fetch did not return the target car."
    for verify_attempt in range(1, 6):
        if verify_attempt > 1:
            time.sleep(1.0)
        check = cpm1_fetch_cars_v2(token)
        if not check.get("success"):
            last_detail = "Source-session garage read-back failed: " + str(check.get("error", "unknown"))[:140]
            continue
        matched_car = None
        for car in check.get("cars", []):
            if not isinstance(car, dict):
                continue
            try:
                if int(car.get("CarID", car.get("carID", car.get("carId")))) == int(car_id):
                    matched_car = car
                    break
            except Exception:
                continue
        if matched_car is None:
            last_detail = f"Garage response contained {len(check.get('cars', []))} cars, but CarID {car_id} was not present (attempt {verify_attempt}/5)."
            continue
        got_value = matched_car.get("Vynils", matched_car.get("vynils"))
        if got_value in (None, "", []):
            last_detail = f"CarID {car_id} was returned, but its Vynils field was missing or empty (attempt {verify_attempt}/5)."
            continue
        try:
            got_records, got_meta = _XENORA_VINYL_EXPORT_NS["_decode_body_field"](got_value)
        except Exception as exc:
            last_detail = f"Read-back Vynils decode failed: {str(exc)[:120]}"
            break
        if len(got_records) != len(expected_records):
            got_hash = hashlib.sha256(got_value.encode("ascii", errors="ignore")).hexdigest()[:16] if isinstance(got_value, str) else "n/a"
            last_detail = (f"Server read-back contains {len(got_records)} records; expected {len(expected_records)}. "
                           f"Original records={_original_vinyl_count}; original wire SHA256={_original_vinyl_sha or 'n/a'}; "
                           f"expected after ZIP preparation={len(expected_records)}; read-back wire SHA256={got_hash}; "
                           f"save HTTP={saved.get('status', 'n/a')}; response={str(saved.get('data', ''))[:180]!r}; "
                           f"source encoder audit={saved.get('payload_audit', {})}; "
                           f"status update={'ok' if not status_warning else 'warning: ' + status_warning}; attempt {verify_attempt}/5.")
            continue
        mismatch = None
        for i, (actual, expected) in enumerate(zip(got_records, expected_records)):
            for field in ("text", "color", "packedData"):
                if actual.get(field) != expected.get(field):
                    mismatch = f"record {i} field '{field}' differs (server={str(actual.get(field))[:80]!r}, expected={str(expected.get(field))[:80]!r})."
                    break
            if mismatch:
                break
            for field in ("position", "scaleRotation", "iconPosition"):
                for axis in ("x", "y", "z"):
                    try:
                        same = math.isclose(float(actual[field][axis]), float(expected[field][axis]), rel_tol=1e-6, abs_tol=1e-6)
                    except Exception:
                        same = False
                    if not same:
                        mismatch = f"record {i} field '{field}.{axis}' differs."
                        break
                if mismatch:
                    break
            if mismatch:
                break
        if mismatch:
            last_detail = "Record count matches, but read-back content differs: " + mismatch
            continue
        internal_car_id = got_meta.get("car_id_in_vinyl_field")
        if internal_car_id is not None and int(internal_car_id) != int(car_id):
            last_detail = f"Vinyl block CarID is {internal_car_id}, expected {car_id}."
            continue
        return len(expected_records), True, (
            f"ZIP-source save verified: all {len(expected_records)} body vinyl records match after read-back "
            f"(attempt {verify_attempt}/5). Source field-array counts: {_source_array_counts}. "
            f"Other target fields and WindowVinyls were retained in their original wire representation."
            + (f" Status update warning: {status_warning}" if status_warning else "")
        )

    return len(expected_records), False, last_detail




@bot.message_handler(content_types=["photo", "document"])
def xenora_vinyl_lab_upload(message):
    chat_id = message.chat.id
    if chat_id not in _XENORA_VINYL_PENDING:
        return
    if _XENORA_VINYL_PENDING.get(chat_id) == "replace_upload":
        try:
            filename, raw, mime = _xv_file_bytes(message)
            if not filename.lower().endswith(".json") and "json" not in mime.lower():
                raise ValueError("Please upload a .json vinyl records file.")
            payload = json.loads(raw.decode("utf-8-sig"))
            if not isinstance(payload, dict) or not isinstance(payload.get("records"), list):
                raise ValueError("This JSON does not contain the expected 'records' array.")
            if not payload["records"]:
                raise ValueError("The records array is empty.")
            if len(payload["records"]) > 279:
                raise ValueError("Maximum allowed vinyl records: 279.")
            _XENORA_VINYL_REPLACE_FILE[chat_id] = payload
            _XENORA_VINYL_PENDING[chat_id] = "replace_carid"
            bot.send_message(chat_id, f"📄 Loaded {len(payload['records'])} vinyl records from <code>{html.escape(filename)}</code>.\nNow send the numeric CarID to replace.", parse_mode="HTML")
        except Exception as exc:
            bot.reply_to(message, "❌ Could not read vinyl JSON: " + str(exc)[:250] + "\nUpload the JSON again or use /vinyllab_cancel.")
        return
    try: _xv_process_upload(message)
    except Exception as exc:
        bot.reply_to(message, "Vinyl Lab processing failed: " + str(exc)[:300])
        if _XENORA_VINYL_PENDING.get(message.from_user.id) != "compare_first": _XENORA_VINYL_PENDING.pop(message.from_user.id, None)

# ====================== OPENROUTER IMAGE-TO-VINYL ======================
# OpenRouter vision model analyzes the uploaded image and returns normalized
# vinyl glyph placements. Existing CPM1 record conversion/save logic is kept.
import sqlite3 as _ai_sqlite3
import base64 as _ai_base64
import re as _ai_re

_AI_DB_PATH = os.getenv("XENORA_AI_CONFIG_DB", "xenora_ai_config.db")
_AI_ADMIN_STATE = {}
_AI_DEFAULT_OPENROUTER_URL = OPENROUTER_API_URL
_AI_DEFAULT_PROMPT = """Represent the image as a coherent, layered arrangement of individual Unicode vinyl glyphs. Preserve the original composition, relative proportions, colors, spacing, and recognizable silhouette. Detect distinct visible components and place them at their actual image-relative positions; do not scatter or uniformly distribute them. Use one suitable Unicode geometric symbol per component (or a short real text fragment when the image contains readable text). Return normalized center x/y, width/height, rotation, and paint order. Keep the whole design centered and compact. Never invent details that are not visible."""


def _ai_db_init():
    with _ai_sqlite3.connect(_AI_DB_PATH) as con:
        con.execute("CREATE TABLE IF NOT EXISTS ai_keys (id INTEGER PRIMARY KEY AUTOINCREMENT, url TEXT NOT NULL, api_key TEXT NOT NULL, created_at REAL NOT NULL)")
        con.execute("CREATE TABLE IF NOT EXISTS ai_settings (name TEXT PRIMARY KEY, value TEXT NOT NULL)")
        con.execute("CREATE TABLE IF NOT EXISTS ai_state (name TEXT PRIMARY KEY, value TEXT NOT NULL)")
        # Remove obsolete OpenRouter endpoint entries from an existing deployment DB.
        con.execute("DELETE FROM ai_keys WHERE url NOT LIKE ?", (OPENROUTER_API_URL,))
        existing = con.execute("SELECT COUNT(*) FROM ai_keys").fetchone()[0]
        if not existing and OPENROUTER_API_KEYS:
            con.executemany(
                "INSERT INTO ai_keys(url,api_key,created_at) VALUES(?,?,?)",
                [(OPENROUTER_API_URL, key, time.time()) for key in OPENROUTER_API_KEYS],
            )


def _ai_set_setting(name, value):
    _ai_db_init()
    with _ai_sqlite3.connect(_AI_DB_PATH) as con:
        con.execute("INSERT OR REPLACE INTO ai_settings(name,value) VALUES(?,?)", (name, value))


def _ai_get_setting(name, default=""):
    _ai_db_init()
    with _ai_sqlite3.connect(_AI_DB_PATH) as con:
        row = con.execute("SELECT value FROM ai_settings WHERE name=?", (name,)).fetchone()
    return row[0] if row else default


def _ai_add_key(key):
    _ai_db_init()
    with _ai_sqlite3.connect(_AI_DB_PATH) as con:
        con.execute("INSERT INTO ai_keys(url,api_key,created_at) VALUES(?,?,?)", (OPENROUTER_API_URL, key, time.time()))


def _ai_list_keys():
    _ai_db_init()
    with _ai_sqlite3.connect(_AI_DB_PATH) as con:
        rows = con.execute("SELECT url,api_key FROM ai_keys ORDER BY id").fetchall()
    return [(u, (k[:7] + "…" + k[-4:] if len(k) > 14 else "••••")) for u,k in rows]


def _ai_remove_key(index):
    _ai_db_init()
    with _ai_sqlite3.connect(_AI_DB_PATH) as con:
        ids = [r[0] for r in con.execute("SELECT id FROM ai_keys ORDER BY id").fetchall()]
        if index < 1 or index > len(ids): return False
        con.execute("DELETE FROM ai_keys WHERE id=?", (ids[index-1],))
    return True


def _ai_key_rows():
    _ai_db_init()
    with _ai_sqlite3.connect(_AI_DB_PATH) as con:
        return con.execute("SELECT id,url,api_key FROM ai_keys ORDER BY id").fetchall()


def _ai_openrouter_request(image_bytes, mime_type, progress_cb=None):
    rows = _ai_key_rows()
    if not rows:
        raise RuntimeError("No OpenRouter API keys configured. Add an OpenRouter key in /admin → AI API Keys.")
    with _ai_sqlite3.connect(_AI_DB_PATH) as con:
        row = con.execute("SELECT value FROM ai_state WHERE name='key_cursor'").fetchone()
    start = int(row[0]) % len(rows) if row else 0
    b64 = _ai_base64.b64encode(image_bytes).decode("ascii")
    glyph_library = list(dict.fromkeys(_XV_SHAPE_LIBRARY.values()))
    custom = _ai_get_setting("character_prompt", "").strip() or _AI_DEFAULT_PROMPT
    prompt = f"""You are a vision-to-vinyl layout engine. Analyze the attached image and return ONLY valid JSON.
CHARACTER / STYLE INSTRUCTIONS:
{custom}

OUTPUT SCHEMA:
{{"vinyls":[{{"glyph":"●","color":"#RRGGBB","x":0.5,"y":0.5,"width":0.1,"height":0.1,"rotation":0,"z":0,"kind":"shape"}}],"summary":{{"detected_components":0,"notes":""}}}}
Rules:
- Detect all meaningful visible shapes/components, up to 279 vinyls. Do not create a regular grid or mosaic.
- Every vinyl must have its own position based on the component's actual center in the image. x and y are normalized 0..1, origin top-left.
- width and height are normalized 0.005..1 and describe the component's visual footprint.
- z is paint order: larger values are foreground/top layers. rotation is degrees.
- Choose each glyph from this Unicode glyph library when possible: {''.join(glyph_library)}
- Use a single suitable Unicode glyph per shape, or a real text fragment no longer than 10 characters for clearly readable text.
- Preserve component colors as #RRGGBB. Keep all components in their true relative locations and proportions.
- Avoid duplicates, random symbols, and invented details. Keep small but meaningful details when possible.
- JSON only. No markdown fences, no prose outside JSON.
"""
    image_data_url = f"data:{mime_type};base64,{b64}"
    last_error = None
    for offset in range(len(rows)):
        idx = (start + offset) % len(rows)
        key_id, _url, api_key = rows[idx]
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://openrouter.ai/",
            "X-Title": "CPM1 Vinyl Lab",
        }
        payload = {
            "model": OPENROUTER_MODEL,
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_data_url}},
            ]}],
            "temperature": 0.15,
            "max_tokens": 12000,
            "response_format": {"type": "json_object"},
        }
        try:
            response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=120)
            if response.status_code in (401, 403, 408, 429, 500, 502, 503, 504):
                last_error = f"OpenRouter key {idx+1} returned HTTP {response.status_code}: {response.text[:180]}"
                continue
            response.raise_for_status()
            data = response.json()
            choices = data.get("choices") or []
            if not choices:
                raise ValueError("OpenRouter response did not contain any choices.")
            content = choices[0].get("message", {}).get("content", "")
            if isinstance(content, list):
                raw_text = "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
            else:
                raw_text = str(content or "")
            raw_text = _ai_re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text.strip(), flags=_ai_re.I)
            parsed = json.loads(raw_text)
            if not isinstance(parsed, dict) or not isinstance(parsed.get("vinyls"), list):
                raise ValueError("OpenRouter response did not contain a vinyls array.")
            with _ai_sqlite3.connect(_AI_DB_PATH) as con:
                con.execute("INSERT OR REPLACE INTO ai_state(name,value) VALUES('key_cursor',?)", (str((idx+1) % len(rows)),))
            return parsed
        except Exception as exc:
            last_error = f"OpenRouter key {idx+1}: {type(exc).__name__}: {str(exc)[:180]}"
            continue
    raise RuntimeError("All configured OpenRouter keys failed. " + str(last_error or "Unknown API error"))

def _ai_hex_rgb(value):
    value = str(value or "#FFFFFF").strip()
    if not _ai_re.fullmatch(r"#[0-9A-Fa-f]{6}", value): return (255,255,255)
    return tuple(int(value[i:i+2],16) for i in (1,3,5))

def _ai_records_from_image(image_bytes, mime_type, progress_cb=None):
    """Deterministic pixel-to-vinyl conversion; no model-invented coordinates.

    CPM1 text vinyls cannot store arbitrary SVG paths. This therefore samples
    the source image into a bounded raster of solid Unicode block vinyls. Each
    record's position and colour are computed directly from source pixels.
    """
    from PIL import Image as _AIImage, ImageOps as _AIImageOps
    import io as _ai_io
    with _AIImage.open(_ai_io.BytesIO(image_bytes)) as source:
        source = _AIImageOps.exif_transpose(source).convert("RGBA")
        original_w, original_h = source.size
        if original_w < 1 or original_h < 1:
            raise ValueError("The uploaded image has invalid dimensions.")
        # Keep aspect ratio while using the available 279 vinyl records.
        aspect = original_w / float(original_h)
        cols = max(1, min(279, int(round((279 * aspect) ** 0.5))))
        rows = max(1, 279 // cols)
        # Resize to the sampling grid; BOX computes area-weighted pixel colour.
        sampled = source.resize((cols, rows), _AIImage.Resampling.BOX)
        pixels = list(sampled.getdata())
    side = float(max(original_w, original_h))
    pad_x = (side - original_w) / 2.0
    pad_y = (side - original_h) / 2.0
    records, preview = [], []
    anchor = _XV_IMAGE_ICON_POSITION_REFERENCES[0]
    cell_w = 1.0 / cols
    cell_h = 1.0 / rows
    for index, rgba in enumerate(pixels):
        col, row = index % cols, index // cols
        r, g, b, alpha = [int(v) for v in rgba]
        if alpha < 8:
            continue
        # The sample location is the exact centre of its source-image cell.
        x = (col + 0.5) / cols
        y = (row + 0.5) / rows
        square_x = (pad_x + x * original_w) / side
        square_y = (pad_y + y * original_h) / side
        square_width = cell_w * original_w / side
        square_height = cell_h * original_h / side
        px, py = _xv_logo_to_vinyl_xy(square_x, square_y)
        z = round(index * _XV_LOGO_Z_STEP, 6)
        records.append({
            "_fieldCount": 6,
            "position": {"x": px, "y": py, "z": z},
            "scaleRotation": {
                "x": round(max(0.05, _XV_LOGO_SCALE_PER_UNIT * square_width / _XV_LOGO_GLYPH_FILL), 6),
                "y": round(max(0.05, _XV_LOGO_SCALE_PER_UNIT * square_height / _XV_LOGO_GLYPH_FILL), 6),
                "z": 0.0,
            },
            "iconPosition": {axis: float(anchor[axis]) for axis in ("x", "y", "z")},
            "text": "█",
            "color": (r << 24) | (g << 16) | (b << 8) | alpha,
            "packedData": _XV_IMAGE_PACKED_DATA,
        })
        preview.append({"glyph": "█", "x": round(x, 6), "y": round(y, 6),
                        "width": round(cell_w, 6), "height": round(cell_h, 6),
                        "rotation": 0.0, "color": "#%02X%02X%02X" % (r, g, b)})
    if not records:
        raise ValueError("The image contains no visible pixels to convert.")
    _xv_validate_cpm1_records(records, max_records=279)
    return {"car_id": None, "records_count": len(records), "records": records,
            "record_limit": 279, "representation": "deterministic_source_pixel_raster",
            "analysis": {"method": "area_averaged_pixel_sampling", "grid": [cols, rows],
                         "source_size": [original_w, original_h],
                         "note": "Every vinyl colour and centre is derived from its corresponding source-image cell; no AI-generated placements."},
            "components_preview": preview}

def _ai_show_car_picker(chat_id, records_payload):
    token, err = _xv_cpm1_auth(chat_id)
    if err: raise RuntimeError(err)
    cars = cpm1_get_cars(token)
    if not isinstance(cars, list) or not cars:
        raise RuntimeError("Could not load your CPM1 garage; no car can be selected.")
    _XENORA_VINYL_REPLACE_FILE[chat_id] = records_payload
    _XENORA_VINYL_PENDING[chat_id] = "ai_select_car"
    m = types.InlineKeyboardMarkup(row_width=2)
    count = 0
    for car in cars[:60]:
        if not isinstance(car, dict): continue
        cid = car.get("CarID", car.get("carID", car.get("carId")))
        try: cid_int = int(cid)
        except Exception: continue
        name = str(car.get("Name") or car.get("carName") or "Car")[:18]
        m.add(types.InlineKeyboardButton(f"{name} · ID {cid_int}", callback_data=f"ai_car_{cid_int}"))
        count += 1
    if not count: raise RuntimeError("No selectable CarID values were returned by the garage.")
    bot.send_message(chat_id, f"<b>AI detected {records_payload['records_count']} placed vinyls.</b>\nSelect the target car:", reply_markup=m, parse_mode="HTML")

# Save the old image handler for non-image Vinyl Lab sample workflows.
_xv_process_upload_legacy = _xv_process_upload

def _xv_process_upload(message):
    uid = message.from_user.id
    mode = _XENORA_VINYL_PENDING.get(uid)
    name, raw, mime = _xv_file_bytes(message)
    is_image = bool(message.photo) or mime.startswith("image/") or name.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"))
    if is_image and mode == "image":
        status = bot.send_message(message.chat.id, "👀 AI working on locating vector data…\n⚡ ANALYZING IMAGE\n━━━━━━━━━━━━━━━━━━")
        try:
            bot.edit_message_text("👀 AI working on locating vector data…\n⚡ DETECTING SHAPES\nAnalyzing components, colors and text…", message.chat.id, status.message_id)
            payload = _ai_records_from_image(raw, mime if mime.startswith("image/") else "image/jpeg")
            bot.edit_message_text(f"👀 AI layout generated\n🧩 XYZ: {payload['records_count']}/{payload['records_count']} ✓\nValidating CPM1 records…", message.chat.id, status.message_id)
            _xv_save_sample(uid, name, "openrouter_ai_vinyl", raw, {"records_count":payload["records_count"],"analysis":payload.get("analysis",{})})
            _ai_show_car_picker(uid, payload)
            bot.edit_message_text(f"✅ AI analysis complete\n👀 VINYL: {payload['records_count']}/279\n🧩 XYZ: {payload['records_count']}/{payload['records_count']} ✓\nSelect a CarID above to save automatically.", message.chat.id, status.message_id)
        except Exception as exc:
            _XENORA_VINYL_PENDING.pop(uid, None)
            _XENORA_VINYL_REPLACE_FILE.pop(uid, None)
            bot.edit_message_text("❌ AI conversion failed: " + str(exc)[:700], message.chat.id, status.message_id)
        return
    return _xv_process_upload_legacy(message)

def _ai_handle_car_selection(call):
    chat_id = call.message.chat.id
    if not is_admin(chat_id) and not (user_sessions.get(chat_id,{}).get("logged_in") and user_sessions.get(chat_id,{}).get("version")=="1"):
        bot.answer_callback_query(call.id, "Login to CPM1 first", show_alert=True); return
    if _XENORA_VINYL_PENDING.get(chat_id) != "ai_select_car":
        bot.answer_callback_query(call.id, "This conversion has expired. Upload the image again.", show_alert=True); return
    try:
        car_id = int(call.data.rsplit("_",1)[-1])
        bot.answer_callback_query(call.id, "Saving AI vinyl layout…")
        bot.send_message(chat_id, f"⏳ Saving {len(_XENORA_VINYL_REPLACE_FILE[chat_id]['records'])} placed vinyls to CarID {car_id}…")
        _XENORA_VINYL_PENDING[chat_id] = "replace_carid"
        count, verified, detail = _xv_import_generated_vinyl_records(chat_id, car_id)
        if verified:
            bot.send_message(chat_id, f"✅ <b>IMAGE TO VINYL complete</b>\nVINYL: {count}/279\nXYZ: {count}/{count} ✓\nCAR ID: <code>{car_id}</code>\n{html.escape(str(detail)[:900])}", parse_mode="HTML")
        else:
            bot.send_message(chat_id, f"⚠️ Save verification did not confirm the complete layout.\nVINYL: {count}\nCAR ID: {car_id}\n{html.escape(str(detail)[:900])}", parse_mode="HTML")
    except Exception as exc:
        bot.send_message(chat_id, "❌ Automatic vinyl save failed: " + str(exc)[:500])
    finally:
        _XENORA_VINYL_PENDING.pop(chat_id, None)
        _XENORA_VINYL_REPLACE_FILE.pop(chat_id, None)

# Register a narrow callback handler before the existing catch-all callback.
@bot.callback_query_handler(func=lambda call: bool(call.data and call.data.startswith("ai_car_")))
def _ai_car_callback(call):
    _ai_handle_car_selection(call)

# =======================================================================

# ═══════════════════════════════════════════════════════════
# 🚀 BOT START
# ═══════════════════════════════════════════════════════════

print("="*60, flush=True)
print("☠️☠️☠️ FANTOM-CPM TOOL BOT - CPM1 + CPM2 ULTIMATE ☠️☠️☠️", flush=True)
print("="*60, flush=True)

# 🧹 Očisti webhook pre pokretanja
# ================================================================
# ================================================================
# The second file used a separate python-telegram-bot application and cpm1_core.py.
# This adapter bridges its synchronous core to the CPMNuker instance already used here,
# avoiding a second polling process or a second bot token.
import io as _bulk_io
import uuid
import html as _bulk_html
import json as _bulk_json
import requests as _bulk_requests

_bulk_http_session = _bulk_requests.Session()






class _BulkNukerAdapter:
    def __init__(self, inner):
        self.inner = inner
    def login(self, *args, **kwargs):
        return run_async(self.inner.login(*args, **kwargs))
    def load(self, *args, **kwargs):
        return run_async(self.inner.load(*args, **kwargs))
    def _send(self, *args, **kwargs):
        return run_async(self.inner._send(*args, **kwargs))
    def _modify(self, *args, **kwargs):
        return run_async(self.inner._modify(*args, **kwargs))
    def set_rank(self, *args, **kwargs):
        return run_async(self.inner.set_rank(*args, **kwargs))
    def unlock_all_features(self, *args, **kwargs):
        return run_async(self.inner.unlock_all_features(*args, **kwargs))
    def save_token(self, *args, **kwargs):
        return self.inner.save_token(*args, **kwargs)
    def get_record(self, *args, **kwargs):
        return self.inner.get_record(*args, **kwargs)

_bulk_nuker = _BulkNukerAdapter(nuker)

import os, uuid, re, struct, base64, zlib
import threading, time, json, html, random, string
from concurrent.futures import ThreadPoolExecutor, as_completed
try:
    import brotli
except ImportError:
    brotli = None
from typing import Any, Dict, List, Optional
import math

# Prefer server environment variables when supplied; otherwise keep the SOURCE_ACCOUNT
# configured earlier in this file (same approach as other in-file settings).
_source_account_fallback = SOURCE_ACCOUNT
SOURCE_ACCOUNT = (
    os.getenv("SOURCE_EMAIL", "").strip() or _source_account_fallback[0],
    os.getenv("SOURCE_PASSWORD", "") or _source_account_fallback[1],
)

CPM_CARS_FETCH_URL = "https://europe-west1-cp-multiplayer.cloudfunctions.net/GetAllCars2"
CPM_CARS_SAVE_URL = "https://europe-west1-cp-multiplayer.cloudfunctions.net/SaveCarsPartially8"

CPM_FIELD_NAMES = {
    1: 'CarID', 2: 'dataVersion', 3: 'vectors', 4: 'floats', 5: 'gears',
    6: 'typeToInstall', 7: 'BoughtParts', 8: 'texts', 9: 'flagID',
    10: 'fsoData', 11: 'installedPoliceLights', 12: 'Vynils', 13: 'WindowVinyls',
}

def cpm1_ios_headers(token):
    return {
        'accept': '*/*',
        'authorization': f'Bearer {token}',
        'content-type': 'application/json; charset=utf-8',
        'user-agent': 'CarParking/265 CFNetwork/3860.600.12 Darwin/25.5.0',
        'x-client-platform': 'IOS',
        'x-client-version': '4.9.10',
        'x-client-deviceid': str(uuid.uuid4()).upper(),
        'x-request-nonce': str(uuid.uuid4()),
        'x-unity-version': '2022.3.62f2',
        'accept-encoding': 'gzip',
        'connection': 'Keep-Alive',
    }

def cpm1_write_memorypack_string(s):
    if s is None or s == "": return struct.pack("<i", 0)
    sb = str(s).encode("utf-8")
    return struct.pack("<ii", -len(sb) - 1, len(sb)) + sb

def cpm1_looks_like_base64(val):
    if not isinstance(val, str): return False
    if len(val) < 4 or len(val) % 4 != 0: return False
    return bool(re.match(r'^[A-Za-z0-9+/]+={0,2}$', val))

def cpm1_deserialize_string_list(b64):
    if not b64 or not isinstance(b64, str): return []
    try: compressed = base64.b64decode(b64)
    except: return []
    try: decompressed = brotli.decompress(compressed)
    except:
        try: decompressed = zlib.decompress(compressed, zlib.MAX_WBITS | 16)
        except: decompressed = compressed
    if not decompressed or len(decompressed) < 4: return []
    out = []
    pos = 0
    count = struct.unpack_from("<i", decompressed, 0)[0]
    pos = 4
    if count <= 0 or count > 100000: return []
    for _ in range(count):
        if pos + 4 > len(decompressed): break
        marker = struct.unpack_from("<i", decompressed, pos)[0]
        pos += 4
        if marker == 0:
            out.append("")
            continue
        if marker == -1: break
        if marker < -1:
            byte_len = -marker - 1
            if pos + 4 > len(decompressed): break
            pos += 4
        else:
            byte_len = marker
        if pos + byte_len > len(decompressed): break
        s = decompressed[pos:pos+byte_len].decode("utf-8", errors="replace")
        pos += byte_len
        out.append(s.replace("\x00", "").strip())
    return out

def cpm1_is_readonly_cpm_id(v):
    if not isinstance(v, str): return False
    x = v.strip().upper()
    return len(x) == 8 and bool(re.match(r'^[A-Z]{2}\d{6}$', x))

def cpm1_generate_random_cpm_id():
    L = string.ascii_uppercase
    D = string.digits
    return ''.join(random.choice(L) for _ in range(2)) + ''.join(random.choice(D) for _ in range(6))

def cpm1_resolve_cpm_id(record):
    val = (record or {}).get("localID")
    if not val or not cpm1_is_readonly_cpm_id(val): val = cpm1_generate_random_cpm_id()
    return str(val).strip().upper()

def cpm1_generated_id_from_car(car):
    for k in ("generatedID", "generatedId", "carGeneratedID", "carGeneratedId"):
        v = car.get(k)
        if v and isinstance(v, str): return v
    texts = car.get("texts")
    if isinstance(texts, str):
        try: texts = cpm1_deserialize_string_list(texts)
        except: texts = []
    if isinstance(texts, list):
        for v in texts:
            if v and isinstance(v, str) and '_' in v and re.search(r'\d', v): return v
    return None

def cpm1_merge_cars_by_id(*car_lists):
    merged = {}
    for lst in car_lists:
        if not isinstance(lst, list): continue
        for car in lst:
            if not isinstance(car, dict): continue
            try: cid = int(car.get("CarID"))
            except: continue
            if cid < 0: continue
            merged[cid] = car
    return [merged[k] for k in sorted(merged.keys())]

def cpm1_replace_uid_in_value(value, src_uid, tgt_uid):
    if not src_uid or src_uid == tgt_uid: return value
    if isinstance(value, str):
        if cpm1_looks_like_base64(value): return value
        return value.replace(str(src_uid), str(tgt_uid))
    if isinstance(value, list): return [cpm1_replace_uid_in_value(v, src_uid, tgt_uid) for v in value]
    if isinstance(value, dict): return {k: cpm1_replace_uid_in_value(v, src_uid, tgt_uid) for k, v in value.items()}
    return value


def cpm1_normalize_car_physics(car):
    if not isinstance(car, dict):
        return car

    floats = car.get("floats")
    if isinstance(floats, list):
        out = []
        for i, v in enumerate(floats):
            try: f = float(v)
            except Exception: f = 0.0
            if math.isnan(f) or math.isinf(f): f = 0.0
            if abs(f) > 1e4: f = max(-1e4, min(1e4, f))
            out.append(f)
        for idx in (5, 6, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 35, 36, 37, 38, 39, 43):
            if idx < len(out):
                if abs(out[idx]) > 80: out[idx] = max(-20.0, min(20.0, out[idx]))
        if len(out) > 19 and abs(out[19]) > 1e6:
            out[19] = 0.0
        car["floats"] = out

    gears = car.get("gears")
    if isinstance(gears, list):
        gout = []
        for v in gears:
            try: f = float(v)
            except Exception: f = -10.0
            if math.isnan(f) or math.isinf(f): f = -10.0
            if abs(f) > 50: f = max(-50.0, min(50.0, f))
            gout.append(f)
        car["gears"] = gout

    vectors = car.get("vectors")
    if isinstance(vectors, list):
        vout = []
        for idx, vec in enumerate(vectors):
            if not isinstance(vec, dict):
                vout.append({"x": 0.0, "y": 0.0, "z": 0.0})
                continue
            try: x = float(vec.get("x") if vec.get("x") is not None else 0)
            except Exception: x = 0.0
            try: y = float(vec.get("y") if vec.get("y") is not None else 0)
            except Exception: y = 0.0
            try: z = float(vec.get("z") if vec.get("z") is not None else 0)
            except Exception: z = 0.0
            if math.isnan(x) or math.isinf(x): x = 0.0
            if math.isnan(y) or math.isinf(y): y = 0.0
            if math.isnan(z) or math.isinf(z): z = 0.0

            def soft(v):
                if abs(v) <= 5.0: return v
                if abs(v) > 200: return max(-30.0, min(30.0, v))
                if abs(v) > 50: return max(-15.0, min(15.0, v))
                return v

            if idx <= 2 and abs(y) > 10: y = max(-2.0, min(2.0, y))
            x, y, z = soft(x), soft(y), soft(z)
            vout.append({"x": x, "y": y, "z": z})
        car["vectors"] = vout

    vyn = car.get("Vynils")
    if isinstance(vyn, dict) and isinstance(vyn.get("allVynils"), list):
        fixed = []
        for vinyl in vyn["allVynils"]:
            if not isinstance(vinyl, dict): continue
            nv = dict(vinyl)
            for fn in ("position", "scaleRotation", "iconPosition"):
                vec = nv.get(fn)
                if not isinstance(vec, dict): continue
                try:
                    x = float(vec.get("x") if vec.get("x") is not None else 0)
                    y = float(vec.get("y") if vec.get("y") is not None else 0)
                    z = float(vec.get("z") if vec.get("z") is not None else 0)
                except Exception: x = y = z = 0.0
                if any(math.isnan(a) or math.isinf(a) for a in (x, y, z)): x = y = z = 0.0
                if abs(x) > 500: x = max(-100.0, min(100.0, x))
                if abs(y) > 500: y = max(-100.0, min(100.0, y))
                if abs(z) > 1e6: z = max(-3600.0, min(3600.0, z))
                nv[fn] = {"x": x, "y": y, "z": z}
            try:
                if "color" in nv and nv["color"] is not None: nv["color"] = int(nv["color"]) & 0xFFFFFFFF
            except Exception: nv["color"] = 0
            try:
                if "packedData" in nv and nv["packedData"] is not None: nv["packedData"] = int(nv["packedData"])
            except Exception: pass
            fixed.append(nv)
        vyn = dict(vyn)
        vyn["allVynils"] = fixed
        try: vyn["CarID"] = int(car.get("CarID") or vyn.get("CarID") or 0)
        except Exception: pass
        car["Vynils"] = vyn

    for junk in ("source_slot", "sourceSlot", "one_car"):
        car.pop(junk, None)
    return car


def cpm1_decode_car_array(value, kind):
    """Decode the source ZIP's base64+Brotli numeric car arrays."""
    if isinstance(value, list):
        return json.loads(json.dumps(value))
    if value is None or value == "":
        return []
    if not isinstance(value, str) or not cpm1_looks_like_base64(value):
        raise ValueError("unsupported encoded car field")
    packed = base64.b64decode(value, validate=True)
    try:
        raw = brotli.decompress(packed)
    except Exception:
        raw = zlib.decompress(packed)
    if len(raw) < 4:
        raise ValueError("packed car field is truncated")
    count = struct.unpack_from("<i", raw, 0)[0]
    if count < 0 or count > 10000:
        raise ValueError("packed car field has invalid item count")
    if kind == "vectors":
        stride = 12
        if len(raw) != 4 + count * stride:
            raise ValueError("packed vector field length does not match count")
        return [dict(zip(("x", "y", "z"), struct.unpack_from("<fff", raw, 4 + i * stride))) for i in range(count)]
    if kind in ("floats", "gears"):
        stride = 4
        if len(raw) != 4 + count * stride:
            raise ValueError(f"packed {kind} field length does not match count")
        return [struct.unpack_from("<f", raw, 4 + i * stride)[0] for i in range(count)]
    if kind == "ints":
        stride = 4
        if len(raw) != 4 + count * stride:
            raise ValueError("packed int field length does not match count")
        return [struct.unpack_from("<i", raw, 4 + i * stride)[0] for i in range(count)]
    raise ValueError("unsupported car array kind")


def cpm1_decode_car_field(car, field):
    kinds = {
        "vectors": "vectors", "floats": "floats", "gears": "gears",
        "typeToInstall": "ints", "BoughtParts": "ints", "fsoData": "ints",
        "installedPoliceLights": "ints",
    }
    if field not in kinds:
        raise ValueError("unsupported car field: " + str(field))
    car[field] = cpm1_decode_car_array(car.get(field), kinds[field])
    return car[field]


# These exact legacy tint constants/indices are part of the ZIP's preparation path.
_XV_LEGACY_TINT_PRESETS = {
    "silver": (0.85, 0.85, 0.88), "chrome": (0.92, 0.92, 0.95),
    "gold": (0.95, 0.75, 0.25), "black": (0.08, 0.08, 0.10),
    "red": (0.85, 0.12, 0.12), "blue": (0.15, 0.35, 0.95),
    "green": (0.12, 0.75, 0.35), "purple": (0.55, 0.20, 0.85),
    "pink": (0.95, 0.40, 0.70), "orange": (0.95, 0.45, 0.10),
    "white": (0.96, 0.96, 0.98), "copper": (0.80, 0.45, 0.25),
}


def cpm1_restore_legacy_preset_tint(car):
    if not isinstance(car, dict):
        return False
    value = car.get("vectors")
    if value is None:
        return False
    try:
        vectors = cpm1_decode_car_array(value, "vectors")
    except Exception:
        return False
    legacy = {}
    ambiguous = set()
    for name, rgb in _XV_LEGACY_TINT_PRESETS.items():
        boosted = tuple(min(1.0, channel * 1.16 + 0.015) for channel in rgb)
        if boosted in legacy and legacy[boosted] != rgb:
            ambiguous.add(boosted)
        else:
            legacy[boosted] = rgb
    indexes = tuple(range(12))
    changed = False
    if len(vectors) >= 12:
        for boosted, original in legacy.items():
            if boosted in ambiguous:
                continue
            try:
                matches = all(
                    isinstance(vectors[idx], dict) and
                    all(abs(float(vectors[idx].get(axis, 0.0)) - boosted[n]) <= 0.001
                        for n, axis in enumerate(("x", "y", "z")))
                    for idx in indexes
                )
            except (TypeError, ValueError):
                matches = False
            if matches:
                for idx in indexes:
                    vectors[idx] = {"x": original[0], "y": original[1], "z": original[2]}
                changed = True
                break
    if changed:
        car["vectors"] = vectors
    return changed


def _xv_decode_all_source_car_fields(car):
    """Expand every numeric array named by the ZIP's 13-field car schema.

    WindowVinyls is intentionally retained in its original base64+Brotli form:
    this operation does not replace that field, and preserving its original wire
    value avoids dropping any unparsed window-vinyl bytes.
    """
    decoded = json.loads(json.dumps(car))
    for field in ("vectors", "floats", "gears", "typeToInstall", "BoughtParts", "fsoData", "installedPoliceLights"):
        if field in decoded and decoded[field] is not None:
            decoded[field] = cpm1_decode_car_array(
                decoded[field],
                "vectors" if field == "vectors" else
                "floats" if field in ("floats", "gears") else "ints"
            )
    if isinstance(decoded.get("texts"), str):
        text_value = decoded["texts"]
        if cpm1_looks_like_base64(text_value):
            decoded["texts"] = cpm1_deserialize_string_list(text_value)
    return decoded


def cpm1_prepare_car(stock_car, cpm_id):
    car_copy = json.loads(json.dumps(stock_car))
    car_id = int(car_copy.get("CarID") or 0)
    for junk in ("source_slot", "sourceSlot", "one_car", "car_id"):
        car_copy.pop(junk, None)
    if isinstance(car_copy.get("Vynils"), dict):
        car_copy["Vynils"]["CarID"] = car_id
    texts = car_copy.get("texts")
    if isinstance(texts, str):
        try: texts = cpm1_deserialize_string_list(texts)
        except: texts = []
    if not isinstance(texts, list): texts = []
    while len(texts) < 4: texts.append('')
    orig = texts[2]
    if isinstance(orig, str) and '_' in orig:
        parts = orig.split('_')
        texts[2] = f"{cpm_id}_" + "_".join(parts[1:])
    else:
        texts[2] = f"{cpm_id}_{car_id}XX000"
    car_copy["texts"] = texts
    cpm1_restore_legacy_preset_tint(car_copy)
    car_copy = cpm1_normalize_car_physics(car_copy)
    return car_copy

def cpm1_build_car_entries(cars, cpm_id):
    entries = []
    for car in cars:
        try: cid = int(car.get("CarID"))
        except: continue
        if cid < 0: continue
        gen = cpm1_generated_id_from_car(car) or f"{cpm_id}_{cid}XX000"
        entries.append([cid, gen])
    return entries

def cpm1_entries_to_sparse(car_entries):
    if not car_entries:
        return {"carGeneratedIDs": [], "carStatus": []}
    ids = []
    for e in car_entries:
        try: ids.append(int(e[0]))
        except: pass
    ids = [i for i in ids if i >= 0]
    if not ids:
        return {"carGeneratedIDs": [], "carStatus": []}
    max_id = max(ids)
    gen_ids = [''] * (max_id + 1)
    statuses = [0] * (max_id + 1)
    for e in car_entries:
        try: cid = int(e[0])
        except: continue
        if 0 <= cid <= max_id:
            gen_ids[cid] = str(e[1]) if e[1] is not None else ''
            statuses[cid] = 1
    return {"carGeneratedIDs": gen_ids, "carStatus": statuses}

def cpm1_sanitize_car_for_encoding(car):
    clean = {}
    for key, value in car.items():
        if isinstance(value, str) and cpm1_looks_like_base64(value):
            clean[key] = value
            continue
        if key == 'floats':
            arr = value if isinstance(value, list) else []
            out = []
            for v in arr:
                try: f = float(v)
                except: f = 0.0
                out.append(f)
            while len(out) < 48: out.append(0.0)
            clean[key] = out
        elif key == 'gears':
            arr = value if isinstance(value, list) else []
            out = []
            for v in arr:
                try: f = float(v)
                except: f = -10.0
                out.append(f)
            clean[key] = out
        elif key == 'vectors':
            arr = value if isinstance(value, list) else []
            out = []
            for vec in arr:
                if isinstance(vec, dict):
                    try: x = float(vec.get('x') or 0)
                    except: x = 0.0
                    try: y = float(vec.get('y') or 0)
                    except: y = 0.0
                    try: z = float(vec.get('z') or 0)
                    except: z = 0.0
                    out.append({'x': x, 'y': y, 'z': z})
                else:
                    out.append({'x': 0.0, 'y': 0.0, 'z': 0.0})
            clean[key] = out
        elif key in ('typeToInstall', 'BoughtParts', 'fsoData', 'installedPoliceLights'):
            arr = value if isinstance(value, list) else []
            out = []
            for v in arr:
                try: iv = int(v)
                except: iv = 0
                out.append(iv)
            clean[key] = out
        elif key == 'texts':
            arr = value if isinstance(value, list) else []
            clean[key] = [str(v) if v is not None else '' for v in arr]
        elif key == 'Vynils':
            if isinstance(value, dict) and isinstance(value.get('allVynils'), list):
                fc = int(value.get('_fieldCount', 2) or 2)
                if fc < 2: fc = 2
                nv = {'_fieldCount': fc, 'allVynils': [], 'CarID': int(car.get('CarID', 0) or 0)}
                if isinstance(value.get('_remainingHex'), str): nv['_remainingHex'] = value['_remainingHex']
                for vinyl in value['allVynils']:
                    if not isinstance(vinyl, dict): continue
                    cv = {'_fieldCount': int(vinyl.get('_fieldCount', 6) or 6)}
                    for fn in ('position', 'scaleRotation', 'iconPosition'):
                        vec = vinyl.get(fn) or {}
                        if not isinstance(vec, dict): vec = {}
                        try: x = float(vec.get('x') or 0)
                        except: x = 0.0
                        try: y = float(vec.get('y') or 0)
                        except: y = 0.0
                        try: z = float(vec.get('z') or 0)
                        except: z = 0.0
                        cv[fn] = {'x': x, 'y': y, 'z': z}
                    cv['text'] = str(vinyl.get('text', '') or '')
                    cv['color'] = int(vinyl['color']) & 0xFFFFFFFF if vinyl.get('color') is not None else 0
                    cv['packedData'] = int(vinyl['packedData']) if vinyl.get('packedData') is not None else 0
                    nv['allVynils'].append(cv)
                clean[key] = nv
            else:
                clean[key] = value
        elif key == 'WindowVinyls':
            if isinstance(value, list):
                out = []
                for vinyl in value:
                    if not isinstance(vinyl, dict): continue
                    cv = {'_fieldCount': int(vinyl.get('_fieldCount', 6) or 6)}
                    for fn in ('position', 'scaleRotation', 'iconPosition'):
                        vec = vinyl.get(fn) or {}
                        if not isinstance(vec, dict): vec = {}
                        try: x = float(vec.get('x') or 0)
                        except: x = 0.0
                        try: y = float(vec.get('y') or 0)
                        except: y = 0.0
                        try: z = float(vec.get('z') or 0)
                        except: z = 0.0
                        cv[fn] = {'x': x, 'y': y, 'z': z}
                    cv['text'] = str(vinyl.get('text', '') or '')
                    cv['color'] = int(vinyl['color']) & 0xFFFFFFFF if vinyl.get('color') is not None else 0
                    cv['packedData'] = int(vinyl['packedData']) if vinyl.get('packedData') is not None else 0
                    out.append(cv)
                clean[key] = out
            else:
                clean[key] = value
        elif key in ('CarID', 'dataVersion', 'flagID'):
            try: clean[key] = int(value)
            except: clean[key] = 0
        else:
            clean[key] = value
    return clean

def cpm1_encode_field_value_binary(name, value):
    if name == 'vectors':
        if not isinstance(value, list): value = []
        buf = struct.pack("<i", len(value))
        for vec in value:
            x = float(vec.get('x') or 0) if isinstance(vec, dict) else 0.0
            y = float(vec.get('y') or 0) if isinstance(vec, dict) else 0.0
            z = float(vec.get('z') or 0) if isinstance(vec, dict) else 0.0
            buf += struct.pack("<fff", x, y, z)
        return buf
    if name in ('floats', 'gears'):
        if not isinstance(value, list): value = []
        buf = struct.pack("<i", len(value))
        for v in value:
            try: f = float(v)
            except: f = 0.0
            buf += struct.pack("<f", f)
        return buf
    if name in ('typeToInstall', 'BoughtParts', 'fsoData', 'installedPoliceLights'):
        if not isinstance(value, list): value = []
        buf = struct.pack("<i", len(value))
        for v in value:
            try: iv = int(v)
            except: iv = 0
            buf += struct.pack("<i", iv)
        return buf
    if name == 'texts':
        if not isinstance(value, list): value = []
        buf = struct.pack("<i", len(value))
        for v in value:
            buf += cpm1_write_memorypack_string(str(v) if v is not None else '')
        return buf
    if name == 'Vynils':
        if not isinstance(value, dict) or not isinstance(value.get('allVynils'), list): return b""
        fc = int(value.get('_fieldCount', 2) or 2)
        parts = [bytes([fc & 0xFF])]
        if fc == 0: return b"".join(parts)
        parts.append(struct.pack("<i", len(value['allVynils'])))
        for vinyl in value['allVynils']:
            if not isinstance(vinyl, dict):
                parts.append(bytes([0]))
                continue
            vfc = int(vinyl.get('_fieldCount', 6) or 6)
            parts.append(bytes([vfc & 0xFF]))
            if vfc == 0: continue
            for fn in ('position', 'scaleRotation', 'iconPosition'):
                vec = vinyl.get(fn) if isinstance(vinyl.get(fn), dict) else {}
                x = float(vec.get('x') or 0)
                y = float(vec.get('y') or 0)
                z = float(vec.get('z') or 0)
                parts.append(struct.pack("<fff", x, y, z))
            parts.append(cpm1_write_memorypack_string(str(vinyl.get('text', '') or '')))
            parts.append(struct.pack("<I", int(vinyl.get('color', 0) or 0) & 0xFFFFFFFF))
            try: pd = int(vinyl.get('packedData', 0) or 0)
            except: pd = 0
            parts.append(struct.pack("<q", pd))
        if fc >= 2:
            carid = value.get('CarID')
            if carid is None and isinstance(value.get('_remainingHex'), str) and value['_remainingHex']:
                try:
                    hx = bytes.fromhex(value['_remainingHex'])
                    carid = struct.unpack_from("<i", hx, 0)[0]
                except: carid = 0
            try: carid = int(carid) if carid is not None else 0
            except: carid = 0
            parts.append(struct.pack("<i", carid))
        return b"".join(parts)
    if name == 'WindowVinyls':
        if not isinstance(value, list): value = []
        parts = [struct.pack("<i", len(value))]
        for vinyl in value:
            if not isinstance(vinyl, dict):
                parts.append(bytes([0]))
                continue
            vfc = int(vinyl.get('_fieldCount', 6) or 6)
            parts.append(bytes([vfc & 0xFF]))
            if vfc == 0: continue
            for fn in ('position', 'scaleRotation', 'iconPosition'):
                vec = vinyl.get(fn) if isinstance(vinyl.get(fn), dict) else {}
                x = float(vec.get('x') or 0)
                y = float(vec.get('y') or 0)
                z = float(vec.get('z') or 0)
                parts.append(struct.pack("<fff", x, y, z))
            parts.append(cpm1_write_memorypack_string(str(vinyl.get('text', '') or '')))
            parts.append(struct.pack("<I", int(vinyl.get('color', 0) or 0) & 0xFFFFFFFF))
            try: pd = int(vinyl.get('packedData', 0) or 0)
            except: pd = 0
            parts.append(struct.pack("<q", pd))
        return b"".join(parts)
    return b""

def cpm1_encode_car_to_memorypack(car):
    fields = []
    for fid, name in CPM_FIELD_NAMES.items():
        if name in car and car[name] is not None:
            fields.append((fid, name, car[name]))
    fields.sort(key=lambda x: x[0])
    parts = [struct.pack("<i", len(fields))]
    for fid, name, value in fields:
        parts.append(struct.pack("<h", fid))
        if name in ('CarID', 'dataVersion', 'flagID'):
            try: iv = int(value)
            except: iv = 0
            parts.append(cpm1_write_memorypack_string(str(iv)))
        elif isinstance(value, str) and cpm1_looks_like_base64(value):
            parts.append(cpm1_write_memorypack_string(value))
        else:
            binv = cpm1_encode_field_value_binary(name, value)
            try: compressed = brotli.compress(binv, quality=4)
            except: compressed = brotli.compress(binv)
            parts.append(cpm1_write_memorypack_string(base64.b64encode(compressed).decode('ascii')))
    return b"".join(parts)


def cpm1_bulk_clone_encode_car_to_memorypack(car):
    # Experimental: bodyKitMeshMods is assigned field ID 14.
    # This local map keeps the shared encoder and Chrome unchanged.
    field_names = dict(CPM_FIELD_NAMES)
    field_names[14] = 'bodyKitMeshMods'

    fields = []
    for fid, name in field_names.items():
        if name in car and car[name] is not None:
            fields.append((fid, name, car[name]))

    fields.sort(key=lambda x: x[0])
    parts = [struct.pack("<i", len(fields))]

    for fid, name, value in fields:
        parts.append(struct.pack("<h", fid))

        if name in ('CarID', 'dataVersion', 'flagID'):
            try:
                iv = int(value)
            except:
                iv = 0
            parts.append(cpm1_write_memorypack_string(str(iv)))
        elif isinstance(value, str) and cpm1_looks_like_base64(value):
            parts.append(cpm1_write_memorypack_string(value))
        else:
            binv = cpm1_encode_field_value_binary(name, value)
            try:
                compressed = brotli.compress(binv, quality=4)
            except:
                compressed = brotli.compress(binv)
            parts.append(cpm1_write_memorypack_string(
                base64.b64encode(compressed).decode('ascii')
            ))

    return b"".join(parts)


def cpm1_encrypt_car_for_bulk_clone(car, uid):
    car = cpm1_normalize_car_physics(car)
    clean = cpm1_sanitize_car_for_encoding(car)
    key = make_xor_key(uid)
    mp = cpm1_bulk_clone_encode_car_to_memorypack(clean)
    compressed = brotli.compress(mp, quality=4)
    encrypted = xor_bytes(compressed, key)
    return "__ver1__" + base64.b64encode(encrypted).decode('ascii')


def cpm1_encrypt_car_for_save(car, uid):
    car = cpm1_normalize_car_physics(car)
    clean = cpm1_sanitize_car_for_encoding(car)
    key = make_xor_key(uid)
    mp = cpm1_encode_car_to_memorypack(clean)
    compressed = brotli.compress(mp, quality=4)
    encrypted = xor_bytes(compressed, key)
    return "__ver1__" + base64.b64encode(encrypted).decode('ascii')

# ===== CPM1 Add Chrome: isolated implementation =====
# Candidate presets discussed earlier; actual in-game effect is not independently confirmed.
CPM1_CALIPERS_CHROME_VECTOR_INDICES = (17, 26)
CPM1_WINDOW_CHROME_VECTOR_INDICES = (4,)
CPM1_RIMS_CHROME_VECTOR_INDICES = (2, 20)
CPM1_HEADLIGHT_CHROME_VECTOR_INDICES = (9,)

CPM1_CHROME_VECTOR_PRESETS = {
    "red": (62.0, 0.111297, 0.111297),
    "green": (0.2013372183, 47.0, 0.2014098167),
    "blue": (0.4084393978, 0.9566029310, 62.0),
    "yellow": (45.0, 0.945031, 0.147315),
    "purple": (0.1490502357, 0.0932884216, 62.0),
    "white": (62.0, 47.0, 45.0),
    "pink": (62.0, 0.1473153830, 0.6466972232),
}

def cpm1_stock_chrome_colour_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("🔴 Red", callback_data="cpm1_stock_chrome_color_red"),
        types.InlineKeyboardButton("🟢 Green", callback_data="cpm1_stock_chrome_color_green"),
    )
    markup.row(
        types.InlineKeyboardButton("🔵 Blue", callback_data="cpm1_stock_chrome_color_blue"),
        types.InlineKeyboardButton("🟡 Yellow / Gold", callback_data="cpm1_stock_chrome_color_yellow"),
    )
    markup.row(
        types.InlineKeyboardButton("🟣 Purple", callback_data="cpm1_stock_chrome_color_purple"),
        types.InlineKeyboardButton("⚪ White", callback_data="cpm1_stock_chrome_color_white"),
    )
    markup.row(types.InlineKeyboardButton("🩷 Pink", callback_data="cpm1_stock_chrome_color_pink"))
    markup.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_stock_chrome_cancel"))
    return markup


def cpm1_chrome_colour_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("🔴 Red", callback_data="cpm1_chrome_color_red"),
        types.InlineKeyboardButton("🟢 Green", callback_data="cpm1_chrome_color_green"),
    )
    markup.row(
        types.InlineKeyboardButton("🔵 Blue", callback_data="cpm1_chrome_color_blue"),
        types.InlineKeyboardButton("🟡 Yellow / Gold", callback_data="cpm1_chrome_color_yellow"),
    )
    markup.row(
        types.InlineKeyboardButton("🟣 Purple", callback_data="cpm1_chrome_color_purple"),
        types.InlineKeyboardButton("⚪ White", callback_data="cpm1_chrome_color_white"),
    )
    markup.row(types.InlineKeyboardButton("🩷 Pink", callback_data="cpm1_chrome_color_pink"))
    markup.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_chrome_cancel"))
    return markup


def cpm1_calipers_chrome_colour_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("🔴 Red", callback_data="cpm1_calipers_chrome_color_red"),
        types.InlineKeyboardButton("🟢 Green", callback_data="cpm1_calipers_chrome_color_green"),
    )
    markup.row(
        types.InlineKeyboardButton("🔵 Blue", callback_data="cpm1_calipers_chrome_color_blue"),
        types.InlineKeyboardButton("🟡 Yellow / Gold", callback_data="cpm1_calipers_chrome_color_yellow"),
    )
    markup.row(
        types.InlineKeyboardButton("🟣 Purple", callback_data="cpm1_calipers_chrome_color_purple"),
        types.InlineKeyboardButton("⚪ White", callback_data="cpm1_calipers_chrome_color_white"),
    )
    markup.row(types.InlineKeyboardButton("🩷 Pink", callback_data="cpm1_calipers_chrome_color_pink"))
    markup.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_calipers_chrome_cancel"))
    return markup


def cpm1_window_chrome_colour_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("🔴 Red", callback_data="cpm1_window_chrome_color_red"),
        types.InlineKeyboardButton("🟢 Green", callback_data="cpm1_window_chrome_color_green"),
    )
    markup.row(
        types.InlineKeyboardButton("🔵 Blue", callback_data="cpm1_window_chrome_color_blue"),
        types.InlineKeyboardButton("🟡 Yellow / Gold", callback_data="cpm1_window_chrome_color_yellow"),
    )
    markup.row(
        types.InlineKeyboardButton("🟣 Purple", callback_data="cpm1_window_chrome_color_purple"),
        types.InlineKeyboardButton("⚪ White", callback_data="cpm1_window_chrome_color_white"),
    )
    markup.row(types.InlineKeyboardButton("🩷 Pink", callback_data="cpm1_window_chrome_color_pink"))
    markup.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_window_chrome_cancel"))
    return markup


def cpm1_headlight_chrome_colour_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("🔴 Red", callback_data="cpm1_headlight_chrome_color_red"),
        types.InlineKeyboardButton("🟢 Green", callback_data="cpm1_headlight_chrome_color_green"),
    )
    markup.row(
        types.InlineKeyboardButton("🔵 Blue", callback_data="cpm1_headlight_chrome_color_blue"),
        types.InlineKeyboardButton("🟡 Yellow / Gold", callback_data="cpm1_headlight_chrome_color_yellow"),
    )
    markup.row(
        types.InlineKeyboardButton("🟣 Purple", callback_data="cpm1_headlight_chrome_color_purple"),
        types.InlineKeyboardButton("⚪ White", callback_data="cpm1_headlight_chrome_color_white"),
    )
    markup.row(types.InlineKeyboardButton("🩷 Pink", callback_data="cpm1_headlight_chrome_color_pink"))
    markup.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_headlight_chrome_cancel"))
    return markup


def cpm1_rims_chrome_colour_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("🔴 Red", callback_data="cpm1_rims_chrome_color_red"),
        types.InlineKeyboardButton("🟢 Green", callback_data="cpm1_rims_chrome_color_green"),
    )
    markup.row(
        types.InlineKeyboardButton("🔵 Blue", callback_data="cpm1_rims_chrome_color_blue"),
        types.InlineKeyboardButton("🟡 Yellow / Gold", callback_data="cpm1_rims_chrome_color_yellow"),
    )
    markup.row(
        types.InlineKeyboardButton("🟣 Purple", callback_data="cpm1_rims_chrome_color_purple"),
        types.InlineKeyboardButton("⚪ White", callback_data="cpm1_rims_chrome_color_white"),
    )
    markup.row(types.InlineKeyboardButton("🩷 Pink", callback_data="cpm1_rims_chrome_color_pink"))
    markup.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_rims_chrome_cancel"))
    return markup


def cpm1_headlight_chrome_colour_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.row(
        types.InlineKeyboardButton("🔴 Red", callback_data="cpm1_headlight_chrome_color_red"),
        types.InlineKeyboardButton("🟢 Green", callback_data="cpm1_headlight_chrome_color_green"),
    )
    markup.row(
        types.InlineKeyboardButton("🔵 Blue", callback_data="cpm1_headlight_chrome_color_blue"),
        types.InlineKeyboardButton("🟡 Yellow / Gold", callback_data="cpm1_headlight_chrome_color_yellow"),
    )
    markup.row(
        types.InlineKeyboardButton("🟣 Purple", callback_data="cpm1_headlight_chrome_color_purple"),
        types.InlineKeyboardButton("⚪ White", callback_data="cpm1_headlight_chrome_color_white"),
    )
    markup.row(types.InlineKeyboardButton("🩷 Pink", callback_data="cpm1_headlight_chrome_color_pink"))
    markup.row(types.InlineKeyboardButton("✖ Cancel", callback_data="cpm1_headlight_chrome_cancel"))
    return markup


def cpm1_chrome_decode_numeric_fields(car):
    """Decode vectors and floats for the Chrome preset experiment."""
    if not isinstance(car, dict):
        raise ValueError("Car record is not an object")

    decoded = json.loads(json.dumps(car))

    for name in ("vectors", "floats"):
        value = decoded.get(name)

        if isinstance(value, list):
            continue
        if not isinstance(value, str) or not value:
            raise ValueError(f"{name}: missing or invalid field")

        raw = brotli.decompress(base64.b64decode(value, validate=True))
        if len(raw) < 4:
            raise ValueError(f"{name}: data too short")

        count = struct.unpack_from("<i", raw, 0)[0]
        width = 12 if name == "vectors" else 4

        if count < 0 or count > 10000 or len(raw) != 4 + count * width:
            raise ValueError(f"{name}: invalid binary structure")

        values = []
        for i in range(count):
            offset = 4 + i * width
            if name == "vectors":
                x, y, z = struct.unpack_from("<fff", raw, offset)
                values.append({"x": x, "y": y, "z": z})
            else:
                values.append(struct.unpack_from("<f", raw, offset)[0])

        decoded[name] = values

    return decoded


def cpm1_chrome_encrypt_without_normalizer(car, firebase_uid):
    # Decode raw server fields; deliberately bypass shared physics normalizer.
    decoded = cpm1_chrome_decode_numeric_fields(car)
    clean = cpm1_sanitize_car_for_encoding(decoded)
    key = make_xor_key(firebase_uid)
    mp = cpm1_encode_car_to_memorypack(clean)
    encrypted = xor_bytes(brotli.compress(mp, quality=4), key)
    return "__ver1__" + base64.b64encode(encrypted).decode("ascii")



def cpm1_chrome_save_one(token, car, firebase_uid):
    try:
        payload = cpm1_chrome_encrypt_without_normalizer(car, firebase_uid)
        r = _bulk_http_session.post(
            CPM_CARS_SAVE_URL, json={"data": payload},
            headers=cpm1_ios_headers(token), timeout=20
        )
        if 200 <= r.status_code < 300:
            return {"success": True}
        return {"success": False, "error": f"HTTP {r.status_code}"}
    except Exception as e:
        return {"success": False, "error": f"{type(e).__name__}: {str(e)[:120]}"}

# Chrome-only HTTP sessions; Bulk Clone keeps its original session.
import threading as _cpm1_chrome_threading
_cpm1_chrome_local = _cpm1_chrome_threading.local()


def _cpm1_chrome_get_session():
    session = getattr(_cpm1_chrome_local, "http_session", None)
    if session is None:
        session = _bulk_requests.Session()
        _cpm1_chrome_local.http_session = session
    return session


def cpm1_chrome_save_isolated(token, car, firebase_uid):
    try:
        payload = cpm1_chrome_encrypt_without_normalizer(car, firebase_uid)
        response = _cpm1_chrome_get_session().post(
            CPM_CARS_SAVE_URL,
            json={"data": payload},
            headers=cpm1_ios_headers(token),
            timeout=20
        )
        if 200 <= response.status_code < 300:
            return {"success": True}
        return {"success": False, "error": f"HTTP {response.status_code}"}
    except Exception as exc:
        return {
            "success": False,
            "error": f"{type(exc).__name__}: {str(exc)[:120]}"
        }


def cpm1_chrome_fetch_isolated(token):
    try:
        response = _cpm1_chrome_get_session().post(
            CPM_CARS_FETCH_URL,
            json={"data": ""},
            headers=cpm1_ios_headers(token),
            timeout=20
        )
        if response.status_code < 200 or response.status_code >= 300:
            return {
                "success": False,
                "error": f"HTTP {response.status_code}",
                "status": response.status_code,
                "cars": []
            }

        parsed = response.json() if response.text else {}
        if isinstance(parsed, str):
            try:
                parsed = json.loads(parsed)
            except Exception:
                pass

        raw_result = None
        if isinstance(parsed, dict):
            if parsed.get("result") is not None:
                raw_result = parsed["result"]
            elif (
                isinstance(parsed.get("data"), dict)
                and parsed["data"].get("result") is not None
            ):
                raw_result = parsed["data"]["result"]

        if raw_result is None:
            return {"success": True, "cars": []}

        cars = []
        try:
            cars = json.loads(raw_result)
        except Exception:
            match = re.search(
                r'\[\s*\{[\s\S]*\}\s*\]',
                str(raw_result)
            )
            if match:
                try:
                    cars = json.loads(match.group(0))
                except Exception:
                    pass

        return {
            "success": True,
            "cars": cars if isinstance(cars, list) else []
        }
    except Exception as exc:
        return {
            "success": False,
            "error": str(exc)[:150],
            "cars": []
        }


def cpm1_chrome_prepare_one(original):
    """Decode and validate one car in a dedicated Add Chrome worker."""
    try:
        if not isinstance(original, dict):
            return {"ok": False, "error": "Invalid car record"}

        car = cpm1_chrome_decode_numeric_fields(original)
        vectors = car.get("vectors")

        if not isinstance(vectors, list) or not vectors:
            return {"ok": False, "error": "Missing vectors"}

        if not isinstance(vectors[0], dict):
            return {"ok": False, "error": "Invalid first vector"}

        return {"ok": True, "car": car}
    except Exception as e:
        return {"ok": False, "error": str(e)[:100]}


def cpm1_add_chrome_process(chat_id, colour, only_car_id=None):
    session = user_sessions.get(chat_id) or {}
    if not session.get("logged_in") or session.get("version") != "1":
        bot.send_message(chat_id, "❌ CPM1 session expired. Log in again.")
        return
    web_uid = session.get("web_uid")
    if not web_uid:
        bot.send_message(chat_id, "❌ CPM1 session ID missing. Log in again.")
        return
    auth = run_async(nuker.get_auth(web_uid))
    if not auth or not auth[0] or not auth[2]:
        bot.send_message(chat_id, "❌ Could not refresh CPM1 session. Log in again.")
        return
    token = auth[2]
    td = nuker.get_token_data(web_uid) or {}
    firebase_uid = td.get("firebase_uid")
    if not firebase_uid:
        bot.send_message(chat_id, "❌ Firebase UID unavailable for this session.")
        return

    result = cpm1_chrome_fetch_isolated(token)
    if not result.get("success"):
        bot.send_message(chat_id, f"❌ Car fetch failed: {str(result.get('error') or 'unknown')[:150]}")
        return
    cars = result.get("cars")
    if not isinstance(cars, list) or not cars:
        bot.send_message(chat_id, "⚠️ No cars returned. Nothing changed.")
        return
    # Fixed Chrome preset from the user-supplied CarID 32 snapshot.
    CHROME_PRESET_152 = {
        "vectors": "G1MBcJ4Htq0jfUiIzeblJ/F87h7BGdx2LH8hZV5YLQYcDa5+grJni8wNTiz0hDKMpd5t0GEHLGebpmn6F4hZ2A0ACOiBOO8J/DdaojIUNl269ZsF",
        "floats": "G9sAKB4Hdiw2YNru+DyI+v22iGaihm52D/FSoGR9IdE/jaGLJ2tmLfwSum6SrDk6bnDiaWIZZjKs8oSbLrja4CE760J5ch4HQAvhdZn2r4L+l9GeCgAAnGVsGAKmWa2Thyh/DYB4T3OgZQ2xArtIJIk7ya/FArx3fSN5PZ+HS2t/BC0AoBQA6BNTZyrINI+1IQA="
    }

    try:
        chrome_source = cpm1_chrome_decode_numeric_fields(CHROME_PRESET_152)
        source_vectors = chrome_source.get("vectors")
        source_floats = chrome_source.get("floats")

        if not isinstance(source_vectors, list) or not isinstance(source_floats, list):
            raise ValueError("Preset vectors/floats did not decode correctly")

        # Send a complete decoded dump of the fixed preset.
        dump_report = {
            "source": "User-supplied CarID 152 snapshot",
            "vectors": source_vectors,
            "floats": source_floats
        }
        dump_file = io.BytesIO(
            json.dumps(dump_report, indent=2, ensure_ascii=False).encode("utf-8")
        )
        dump_file.name = "CPM1_Car152_Chrome_Preset.txt"

        bot.send_document(
            chat_id,
            document=dump_file,
            caption="Fixed CarID 152 preset: complete vectors and floats."
        )

    except Exception as exc:
        bot.send_message(
            chat_id,
            f"❌ Fixed Chrome preset could not be decoded: {type(exc).__name__}: {str(exc)[:150]}"
        )
        return

    if only_car_id is not None:
        cars = [c for c in cars if isinstance(c, dict) and str(c.get("CarID")) == str(only_car_id)]
        if not cars:
            bot.send_message(chat_id, f"❌ CarID {only_car_id} not found. Nothing changed.")
            return

    target = CPM1_CHROME_VECTOR_PRESETS[colour]
    chrome_vectors_for_colour = json.loads(json.dumps(source_vectors))
    if not chrome_vectors_for_colour or not isinstance(chrome_vectors_for_colour[0], dict):
        bot.send_message(chat_id, "❌ CarID 152 preset has no valid first vector.")
        return
    # Match the game's 32-bit float storage precision before verification.
    chrome_vectors_for_colour[0] = {
        "x": struct.unpack("<f", struct.pack("<f", target[0]))[0],
        "y": struct.unpack("<f", struct.pack("<f", target[1]))[0],
        "z": struct.unpack("<f", struct.pack("<f", target[2]))[0],
    }
    label = f"CarID 152 {colour.title()} Chrome preset"
    progress = bot.send_message(chat_id, f"⏳ Add Chrome ({label}) started for {len(cars)} car(s). Using 8 concurrent workers.")
    ok_count = skip_count = fail_count = 0

    # Prepare records, then save and verify up to eight cars concurrently.
    with ThreadPoolExecutor(
        max_workers=8,
        thread_name_prefix="cpm1-chrome-prepare"
    ) as prepare_pool:
        prepared_cars = list(
            prepare_pool.map(cpm1_chrome_prepare_one, cars)
        )

    def _process_design_chrome(prepared):
        try:
            if not prepared.get("ok"):
                return "skip"

            car = prepared["car"]
            vectors = car.get("vectors")
            if (
                not isinstance(vectors, list)
                or not vectors
                or not isinstance(vectors[0], dict)
            ):
                return "skip"

            car_id = car.get("CarID")
            car["vectors"] = json.loads(json.dumps(chrome_vectors_for_colour))
            car["floats"] = json.loads(json.dumps(source_floats))

            saved = cpm1_chrome_save_isolated(token, car, firebase_uid)
            if not saved.get("success"):
                return "fail"

            check = cpm1_chrome_fetch_isolated(token)
            if not check.get("success"):
                return "fail"

            found = next(
                (
                    item for item in check.get("cars", [])
                    if isinstance(item, dict)
                    and str(item.get("CarID")) == str(car_id)
                ),
                None
            )
            if isinstance(found, dict):
                found = cpm1_chrome_decode_numeric_fields(found)

            vv = found.get("vectors") if isinstance(found, dict) else None
            ff = found.get("floats") if isinstance(found, dict) else None

            matched = (
                isinstance(vv, list)
                and isinstance(ff, list)
                and vv == chrome_vectors_for_colour
                and ff == source_floats
            )
            vinyls_match = (
                isinstance(found, dict)
                and found.get("Vynils") == car.get("Vynils")
                and found.get("WindowVinyls") == car.get("WindowVinyls")
            )

            return "ok" if matched and vinyls_match else "fail"
        except Exception:
            return "fail"

    completed = 0
    with ThreadPoolExecutor(
        max_workers=8,
        thread_name_prefix="cpm1-chrome-save-verify"
    ) as chrome_pool:
        futures = [
            chrome_pool.submit(_process_design_chrome, item)
            for item in prepared_cars
        ]

        for future in as_completed(futures):
            try:
                outcome = future.result()
            except Exception:
                outcome = "fail"

            completed += 1
            if outcome == "ok":
                ok_count += 1
            elif outcome == "skip":
                skip_count += 1
            else:
                fail_count += 1

            if completed % 5 == 0 or completed == len(futures):
                try:
                    bot.edit_message_text(
                        f"⏳ {label}: {completed}/{len(cars)} processed\\n"
                        f"Verified: {ok_count}\\n"
                        f"Failed/unverified: {fail_count}\\n"
                        f"Skipped: {skip_count}",
                        chat_id, progress.message_id
                    )
                except Exception:
                    pass

    summary = (
        f"✨ Add Chrome finished ({label})\nSelected: {len(cars)}"
        f"\nVerified saves: {ok_count}\nFailed/unverified: {fail_count}"
        f"\nSkipped: {skip_count}"
    )
    try:
        bot.edit_message_text(summary, chat_id, progress.message_id)
    except Exception:
        bot.send_message(chat_id, summary)



def _cpm1_run_isolated_chrome_workers(
    chat_id, cars, token, firebase_uid, indices, expected, label
):
    """Run isolated Chrome updates using eight preparation and save workers."""
    progress = bot.send_message(
        chat_id,
        f"⏳ {label} started for {len(cars)} car(s). Using 8 concurrent workers."
    )

    def prepare_one(original):
        try:
            return cpm1_chrome_prepare_one(original)
        except Exception as exc:
            return {"ok": False, "error": type(exc).__name__}

    with ThreadPoolExecutor(max_workers=8, thread_name_prefix="cpm1-isolated-chrome-prepare") as pool:
        prepared_cars = list(pool.map(prepare_one, cars))

    def process_one(prepared):
        try:
            if not isinstance(prepared, dict) or not prepared.get("ok"):
                return "skip", "Skipped: invalid car data"

            car = prepared["car"]
            vectors = car.get("vectors")
            if (
                not isinstance(vectors, list)
                or len(vectors) <= max(indices)
                or any(not isinstance(vectors[i], dict) for i in indices)
            ):
                return "skip", "Skipped: required vector entries unavailable"

            original_vectors = json.loads(json.dumps(vectors))
            original_floats = json.loads(json.dumps(car.get("floats")))
            original_vinyls = car.get("Vynils")
            original_window_vinyls = car.get("WindowVinyls")
            car_id = car.get("CarID")

            for index in indices:
                vectors[index] = dict(expected)

            saved = cpm1_chrome_save_isolated(token, car, firebase_uid)
            if not saved.get("success"):
                return "fail", "Save failed"

            checked = cpm1_chrome_fetch_isolated(token)
            if not checked.get("success"):
                return "fail", "Could not verify saved car"

            found = next(
                (
                    item for item in checked.get("cars", [])
                    if isinstance(item, dict)
                    and str(item.get("CarID")) == str(car_id)
                ),
                None
            )
            if not isinstance(found, dict):
                return "fail", "Car missing during verification"

            found = cpm1_chrome_decode_numeric_fields(found)
            saved_vectors = found.get("vectors")
            saved_floats = found.get("floats")

            selected_match = (
                isinstance(saved_vectors, list)
                and len(saved_vectors) > max(indices)
                and all(saved_vectors[i] == expected for i in indices)
            )
            other_vectors_match = (
                isinstance(saved_vectors, list)
                and len(saved_vectors) == len(original_vectors)
                and all(
                    saved_vectors[i] == original_vectors[i]
                    for i in range(len(original_vectors))
                    if i not in indices
                )
            )
            floats_match = saved_floats == original_floats
            vinyls_match = (
                found.get("Vynils") == original_vinyls
                and found.get("WindowVinyls") == original_window_vinyls
            )

            if selected_match and other_vectors_match and floats_match and vinyls_match:
                return "ok", "Verified"
            return "fail", "Saved, but verification did not match"

        except Exception as exc:
            return "fail", f"Error: {type(exc).__name__}"

    ok_count = skip_count = fail_count = completed = 0

    with ThreadPoolExecutor(max_workers=8, thread_name_prefix="cpm1-isolated-chrome-save-verify") as pool:
        futures = [pool.submit(process_one, item) for item in prepared_cars]

        for future in as_completed(futures):
            status, outcome = future.result()
            completed += 1
            if status == "ok":
                ok_count += 1
            elif status == "skip":
                skip_count += 1
            else:
                fail_count += 1

            if completed % 5 == 0 or completed == len(futures):
                try:
                    bot.edit_message_text(
                        f"⏳ {label}: {completed}/{len(cars)} processed\n"
                        f"Verified: {ok_count}\n"
                        f"Failed/unverified: {fail_count}\n"
                        f"Skipped: {skip_count}\n"
                        f"Last: {outcome}",
                        chat_id,
                        progress.message_id
                    )
                except Exception:
                    pass

    return ok_count, skip_count, fail_count


def cpm1_add_calipers_chrome_process(chat_id, colour, only_car_id=None):
    """Change only the six candidate caliper vectors; preserve all other car data."""
    session = user_sessions.get(chat_id) or {}
    if not session.get("logged_in") or session.get("version") != "1":
        bot.send_message(chat_id, "❌ CPM1 session expired. Log in again.")
        return

    web_uid = session.get("web_uid")
    if not web_uid:
        bot.send_message(chat_id, "❌ CPM1 session ID missing. Log in again.")
        return

    target = CPM1_CHROME_VECTOR_PRESETS.get(colour)
    if target is None:
        bot.send_message(chat_id, "❌ Unknown Calipers Chrome colour.")
        return

    auth = run_async(nuker.get_auth(web_uid))
    if not auth or not auth[0] or not auth[2]:
        bot.send_message(chat_id, "❌ Could not refresh CPM1 session. Log in again.")
        return

    token = auth[2]
    token_data = nuker.get_token_data(web_uid) or {}
    firebase_uid = token_data.get("firebase_uid")
    if not firebase_uid:
        bot.send_message(chat_id, "❌ Firebase UID unavailable for this session.")
        return

    fetched = cpm1_chrome_fetch_isolated(token)
    if not fetched.get("success"):
        bot.send_message(
            chat_id,
            f"❌ Car fetch failed: {str(fetched.get('error') or 'unknown')[:150]}"
        )
        return

    cars = fetched.get("cars")
    if not isinstance(cars, list) or not cars:
        bot.send_message(chat_id, "⚠️ No cars returned. Nothing changed.")
        return

    if only_car_id is not None:
        cars = [
            car for car in cars
            if isinstance(car, dict)
            and str(car.get("CarID")) == str(only_car_id)
        ]
        if not cars:
            bot.send_message(
                chat_id,
                f"❌ CarID {only_car_id} not found. Nothing changed."
            )
            return

    # Match the game's 32-bit float storage precision.
    expected = {
        "x": struct.unpack("<f", struct.pack("<f", target[0]))[0],
        "y": struct.unpack("<f", struct.pack("<f", target[1]))[0],
        "z": struct.unpack("<f", struct.pack("<f", target[2]))[0],
    }

    indices = CPM1_CALIPERS_CHROME_VECTOR_INDICES
    label = f"Calipers Chrome — {colour.title()}"
    ok_count, skip_count, fail_count = _cpm1_run_isolated_chrome_workers(
        chat_id, cars, token, firebase_uid, indices, expected, label
    )

    summary = (
        f"🛞 Calipers Chrome finished ({colour.title()})"
        f"\\nSelected: {len(cars)}"
        f"\\nVerified saves: {ok_count}"
        f"\\nFailed/unverified: {fail_count}"
        f"\\nSkipped: {skip_count}"
        f"\\nChanged vector positions: {', '.join(map(str, indices))}"
    )

    try:
        bot.edit_message_text(summary, chat_id, progress.message_id)
    except Exception:
        bot.send_message(chat_id, summary)


def cpm1_add_window_chrome_process(chat_id, colour, only_car_id=None):
    """Change only the single candidate window vector; preserve all other car data."""
    session = user_sessions.get(chat_id) or {}
    if not session.get("logged_in") or session.get("version") != "1":
        bot.send_message(chat_id, "❌ CPM1 session expired. Log in again.")
        return

    web_uid = session.get("web_uid")
    if not web_uid:
        bot.send_message(chat_id, "❌ CPM1 session ID missing. Log in again.")
        return

    target = CPM1_CHROME_VECTOR_PRESETS.get(colour)
    if target is None:
        bot.send_message(chat_id, "❌ Unknown Window Chrome colour.")
        return

    auth = run_async(nuker.get_auth(web_uid))
    if not auth or not auth[0] or not auth[2]:
        bot.send_message(chat_id, "❌ Could not refresh CPM1 session. Log in again.")
        return

    token = auth[2]
    token_data = nuker.get_token_data(web_uid) or {}
    firebase_uid = token_data.get("firebase_uid")
    if not firebase_uid:
        bot.send_message(chat_id, "❌ Firebase UID unavailable for this session.")
        return

    fetched = cpm1_chrome_fetch_isolated(token)
    if not fetched.get("success"):
        bot.send_message(
            chat_id,
            f"❌ Car fetch failed: {str(fetched.get('error') or 'unknown')[:150]}"
        )
        return

    cars = fetched.get("cars")
    if not isinstance(cars, list) or not cars:
        bot.send_message(chat_id, "⚠️ No cars returned. Nothing changed.")
        return

    if only_car_id is not None:
        cars = [
            car for car in cars
            if isinstance(car, dict)
            and str(car.get("CarID")) == str(only_car_id)
        ]
        if not cars:
            bot.send_message(
                chat_id,
                f"❌ CarID {only_car_id} not found. Nothing changed."
            )
            return

    # Match the game's 32-bit float storage precision.
    expected = {
        "x": struct.unpack("<f", struct.pack("<f", target[0]))[0],
        "y": struct.unpack("<f", struct.pack("<f", target[1]))[0],
        "z": struct.unpack("<f", struct.pack("<f", target[2]))[0],
    }

    indices = CPM1_WINDOW_CHROME_VECTOR_INDICES
    label = f"Window Chrome — {colour.title()}"
    ok_count, skip_count, fail_count = _cpm1_run_isolated_chrome_workers(
        chat_id, cars, token, firebase_uid, indices, expected, label
    )

    summary = (
        f"🛞 Window Chrome finished ({colour.title()})"
        f"\\nSelected: {len(cars)}"
        f"\\nVerified saves: {ok_count}"
        f"\\nFailed/unverified: {fail_count}"
        f"\\nSkipped: {skip_count}"
        f"\\nChanged vector positions: {', '.join(map(str, indices))}"
    )

    try:
        bot.edit_message_text(summary, chat_id, progress.message_id)
    except Exception:
        bot.send_message(chat_id, summary)


def cpm1_add_headlight_chrome_process(chat_id, colour, only_car_id=None):
    """Change only the single candidate headlight vector; preserve all other car data."""
    session = user_sessions.get(chat_id) or {}
    if not session.get("logged_in") or session.get("version") != "1":
        bot.send_message(chat_id, "❌ CPM1 session expired. Log in again.")
        return

    web_uid = session.get("web_uid")
    if not web_uid:
        bot.send_message(chat_id, "❌ CPM1 session ID missing. Log in again.")
        return

    target = CPM1_CHROME_VECTOR_PRESETS.get(colour)
    if target is None:
        bot.send_message(chat_id, "❌ Unknown Headlight Chrome colour.")
        return

    auth = run_async(nuker.get_auth(web_uid))
    if not auth or not auth[0] or not auth[2]:
        bot.send_message(chat_id, "❌ Could not refresh CPM1 session. Log in again.")
        return

    token = auth[2]
    token_data = nuker.get_token_data(web_uid) or {}
    firebase_uid = token_data.get("firebase_uid")
    if not firebase_uid:
        bot.send_message(chat_id, "❌ Firebase UID unavailable for this session.")
        return

    fetched = cpm1_chrome_fetch_isolated(token)
    if not fetched.get("success"):
        bot.send_message(
            chat_id,
            f"❌ Car fetch failed: {str(fetched.get('error') or 'unknown')[:150]}"
        )
        return

    cars = fetched.get("cars")
    if not isinstance(cars, list) or not cars:
        bot.send_message(chat_id, "⚠️ No cars returned. Nothing changed.")
        return

    if only_car_id is not None:
        cars = [
            car for car in cars
            if isinstance(car, dict)
            and str(car.get("CarID")) == str(only_car_id)
        ]
        if not cars:
            bot.send_message(
                chat_id,
                f"❌ CarID {only_car_id} not found. Nothing changed."
            )
            return

    # Match the game's 32-bit float storage precision.
    expected = {
        "x": struct.unpack("<f", struct.pack("<f", target[0]))[0],
        "y": struct.unpack("<f", struct.pack("<f", target[1]))[0],
        "z": struct.unpack("<f", struct.pack("<f", target[2]))[0],
    }

    indices = CPM1_HEADLIGHT_CHROME_VECTOR_INDICES
    label = f"Headlight Chrome — {colour.title()}"
    ok_count, skip_count, fail_count = _cpm1_run_isolated_chrome_workers(
        chat_id, cars, token, firebase_uid, indices, expected, label
    )

    summary = (
        f"🛞 Headlight Chrome finished ({colour.title()})"
        f"\\nSelected: {len(cars)}"
        f"\\nVerified saves: {ok_count}"
        f"\\nFailed/unverified: {fail_count}"
        f"\\nSkipped: {skip_count}"
        f"\\nChanged vector positions: {', '.join(map(str, indices))}"
    )

    try:
        bot.edit_message_text(summary, chat_id, progress.message_id)
    except Exception:
        bot.send_message(chat_id, summary)


def cpm1_add_rims_chrome_process(chat_id, colour, only_car_id=None):
    """Change only the single candidate rims vectors; preserve all other car data."""
    session = user_sessions.get(chat_id) or {}
    if not session.get("logged_in") or session.get("version") != "1":
        bot.send_message(chat_id, "❌ CPM1 session expired. Log in again.")
        return

    web_uid = session.get("web_uid")
    if not web_uid:
        bot.send_message(chat_id, "❌ CPM1 session ID missing. Log in again.")
        return

    target = CPM1_CHROME_VECTOR_PRESETS.get(colour)
    if target is None:
        bot.send_message(chat_id, "❌ Unknown Rims Chrome colour.")
        return

    auth = run_async(nuker.get_auth(web_uid))
    if not auth or not auth[0] or not auth[2]:
        bot.send_message(chat_id, "❌ Could not refresh CPM1 session. Log in again.")
        return

    token = auth[2]
    token_data = nuker.get_token_data(web_uid) or {}
    firebase_uid = token_data.get("firebase_uid")
    if not firebase_uid:
        bot.send_message(chat_id, "❌ Firebase UID unavailable for this session.")
        return

    fetched = cpm1_chrome_fetch_isolated(token)
    if not fetched.get("success"):
        bot.send_message(
            chat_id,
            f"❌ Car fetch failed: {str(fetched.get('error') or 'unknown')[:150]}"
        )
        return

    cars = fetched.get("cars")
    if not isinstance(cars, list) or not cars:
        bot.send_message(chat_id, "⚠️ No cars returned. Nothing changed.")
        return

    if only_car_id is not None:
        cars = [
            car for car in cars
            if isinstance(car, dict)
            and str(car.get("CarID")) == str(only_car_id)
        ]
        if not cars:
            bot.send_message(
                chat_id,
                f"❌ CarID {only_car_id} not found. Nothing changed."
            )
            return

    # Match the game's 32-bit float storage precision.
    expected = {
        "x": struct.unpack("<f", struct.pack("<f", target[0]))[0],
        "y": struct.unpack("<f", struct.pack("<f", target[1]))[0],
        "z": struct.unpack("<f", struct.pack("<f", target[2]))[0],
    }

    indices = CPM1_RIMS_CHROME_VECTOR_INDICES
    label = f"Rims Chrome — {colour.title()}"
    ok_count, skip_count, fail_count = _cpm1_run_isolated_chrome_workers(
        chat_id, cars, token, firebase_uid, indices, expected, label
    )

    summary = (
        f"🛞 Rims Chrome finished ({colour.title()})"
        f"\\nSelected: {len(cars)}"
        f"\\nVerified saves: {ok_count}"
        f"\\nFailed/unverified: {fail_count}"
        f"\\nSkipped: {skip_count}"
        f"\\nChanged vector positions: {', '.join(map(str, indices))}"
    )

    try:
        bot.edit_message_text(summary, chat_id, progress.message_id)
    except Exception:
        bot.send_message(chat_id, summary)


def cpm1_add_headlight_chrome_process(chat_id, colour, only_car_id=None):
    """Change only the single candidate headlight vector; preserve all other car data."""
    session = user_sessions.get(chat_id) or {}
    if not session.get("logged_in") or session.get("version") != "1":
        bot.send_message(chat_id, "❌ CPM1 session expired. Log in again.")
        return

    web_uid = session.get("web_uid")
    if not web_uid:
        bot.send_message(chat_id, "❌ CPM1 session ID missing. Log in again.")
        return

    target = CPM1_CHROME_VECTOR_PRESETS.get(colour)
    if target is None:
        bot.send_message(chat_id, "❌ Unknown Headlight Chrome colour.")
        return

    auth = run_async(nuker.get_auth(web_uid))
    if not auth or not auth[0] or not auth[2]:
        bot.send_message(chat_id, "❌ Could not refresh CPM1 session. Log in again.")
        return

    token = auth[2]
    token_data = nuker.get_token_data(web_uid) or {}
    firebase_uid = token_data.get("firebase_uid")
    if not firebase_uid:
        bot.send_message(chat_id, "❌ Firebase UID unavailable for this session.")
        return

    fetched = cpm1_chrome_fetch_isolated(token)
    if not fetched.get("success"):
        bot.send_message(
            chat_id,
            f"❌ Car fetch failed: {str(fetched.get('error') or 'unknown')[:150]}"
        )
        return

    cars = fetched.get("cars")
    if not isinstance(cars, list) or not cars:
        bot.send_message(chat_id, "⚠️ No cars returned. Nothing changed.")
        return

    if only_car_id is not None:
        cars = [
            car for car in cars
            if isinstance(car, dict)
            and str(car.get("CarID")) == str(only_car_id)
        ]
        if not cars:
            bot.send_message(
                chat_id,
                f"❌ CarID {only_car_id} not found. Nothing changed."
            )
            return

    # Match the game's 32-bit float storage precision.
    expected = {
        "x": struct.unpack("<f", struct.pack("<f", target[0]))[0],
        "y": struct.unpack("<f", struct.pack("<f", target[1]))[0],
        "z": struct.unpack("<f", struct.pack("<f", target[2]))[0],
    }

    indices = CPM1_HEADLIGHT_CHROME_VECTOR_INDICES
    label = f"Headlight Chrome — {colour.title()}"
    ok_count, skip_count, fail_count = _cpm1_run_isolated_chrome_workers(
        chat_id, cars, token, firebase_uid, indices, expected, label
    )

    summary = (
        f"🛞 Headlight Chrome finished ({colour.title()})"
        f"\\nSelected: {len(cars)}"
        f"\\nVerified saves: {ok_count}"
        f"\\nFailed/unverified: {fail_count}"
        f"\\nSkipped: {skip_count}"
        f"\\nChanged vector positions: {', '.join(map(str, indices))}"
    )

    try:
        bot.edit_message_text(summary, chat_id, progress.message_id)
    except Exception:
        bot.send_message(chat_id, summary)


def cpm1_add_stock_chrome_process(chat_id, colour, only_car_id=None):
    session = user_sessions.get(chat_id) or {}
    if not session.get("logged_in") or session.get("version") != "1":
        bot.send_message(chat_id, "❌ CPM1 session expired. Log in again.")
        return
    web_uid = session.get("web_uid")
    if not web_uid:
        bot.send_message(chat_id, "❌ CPM1 session ID missing. Log in again.")
        return
    auth = run_async(nuker.get_auth(web_uid))
    if not auth or not auth[0] or not auth[2]:
        bot.send_message(chat_id, "❌ Could not refresh CPM1 session. Log in again.")
        return
    token = auth[2]
    td = nuker.get_token_data(web_uid) or {}
    firebase_uid = td.get("firebase_uid")
    if not firebase_uid:
        bot.send_message(chat_id, "❌ Firebase UID unavailable for this session.")
        return

    result = cpm1_chrome_fetch_isolated(token)
    if not result.get("success"):
        bot.send_message(chat_id, f"❌ Car fetch failed: {str(result.get('error') or 'unknown')[:150]}")
        return
    cars = result.get("cars")
    if not isinstance(cars, list) or not cars:
        bot.send_message(chat_id, "⚠️ No cars returned. Nothing changed.")
        return
    if only_car_id is not None:
        cars = [c for c in cars if isinstance(c, dict) and str(c.get("CarID")) == str(only_car_id)]
        if not cars:
            bot.send_message(chat_id, f"❌ CarID {only_car_id} not found. Nothing changed.")
            return

    target = CPM1_CHROME_VECTOR_PRESETS[colour]
    label = {
        "red": "Red",
        "green": "Green",
        "blue": "Blue",
        "yellow": "Yellow / Gold",
        "purple": "Purple",
        "white": "White",
        "pink": "Pink",
    }[colour]
    progress = bot.send_message(chat_id, f"⏳ Stock Cars Chrome ({label}) started for {len(cars)} car(s). Using 8 concurrent workers.")
    ok_count = skip_count = fail_count = 0

    # Prepare records, then save and verify up to eight cars concurrently.
    with ThreadPoolExecutor(
        max_workers=8,
        thread_name_prefix="cpm1-stock-chrome-prepare"
    ) as prepare_pool:
        prepared_cars = list(
            prepare_pool.map(cpm1_chrome_prepare_one, cars)
        )

    def _process_stock_chrome(prepared):
        try:
            if not prepared.get("ok"):
                return "skip"

            car = prepared["car"]
            vectors = car.get("vectors")
            if (
                not isinstance(vectors, list)
                or not vectors
                or not isinstance(vectors[0], dict)
            ):
                return "skip"

            car_id = car.get("CarID")
            original_vinyls = car.get("Vynils")
            original_window_vinyls = car.get("WindowVinyls")

            vectors[0] = {
                "x": struct.unpack("<f", struct.pack("<f", target[0]))[0],
                "y": struct.unpack("<f", struct.pack("<f", target[1]))[0],
                "z": struct.unpack("<f", struct.pack("<f", target[2]))[0],
            }

            saved = cpm1_chrome_save_isolated(token, car, firebase_uid)
            if not saved.get("success"):
                return "fail"

            check = cpm1_chrome_fetch_isolated(token)
            if not check.get("success"):
                return "fail"

            found = next(
                (
                    item for item in check.get("cars", [])
                    if isinstance(item, dict)
                    and str(item.get("CarID")) == str(car_id)
                ),
                None
            )
            if isinstance(found, dict):
                found = cpm1_chrome_decode_numeric_fields(found)

            vv = found.get("vectors") if isinstance(found, dict) else None
            try:
                matched = isinstance(vv, list) and bool(vv) and all(
                    abs(float(vv[0].get(axis, 0)) - target[i]) < 0.0001
                    for i, axis in enumerate(("x", "y", "z"))
                )
            except Exception:
                matched = False

            vinyls_match = (
                isinstance(found, dict)
                and found.get("Vynils") == original_vinyls
                and found.get("WindowVinyls") == original_window_vinyls
            )

            return "ok" if matched and vinyls_match else "fail"
        except Exception:
            return "fail"

    completed = 0
    with ThreadPoolExecutor(
        max_workers=8,
        thread_name_prefix="cpm1-stock-chrome-save-verify"
    ) as chrome_pool:
        futures = [
            chrome_pool.submit(_process_stock_chrome, item)
            for item in prepared_cars
        ]

        for future in as_completed(futures):
            try:
                outcome = future.result()
            except Exception:
                outcome = "fail"

            completed += 1
            if outcome == "ok":
                ok_count += 1
            elif outcome == "skip":
                skip_count += 1
            else:
                fail_count += 1

            if completed % 5 == 0 or completed == len(futures):
                try:
                    bot.edit_message_text(
                        f"⏳ {label}: {completed}/{len(cars)} processed\\n"
                        f"Verified: {ok_count}\\n"
                        f"Failed/unverified: {fail_count}\\n"
                        f"Skipped: {skip_count}",
                        chat_id, progress.message_id
                    )
                except Exception:
                    pass

    summary = (
        f"✨ Stock Cars Chrome finished ({label})\nSelected: {len(cars)}"
        f"\nVerified saves: {ok_count}\nFailed/unverified: {fail_count}"
        f"\nSkipped: {skip_count}"
    )
    try:
        bot.edit_message_text(summary, chat_id, progress.message_id)
    except Exception:
        bot.send_message(chat_id, summary)


def cpm1_fetch_cars_v2(token):
    try:
        resp = _bulk_http_session.post(CPM_CARS_FETCH_URL, json={"data": ""}, headers=cpm1_ios_headers(token), timeout=20)
        if resp.status_code < 200 or resp.status_code >= 300:
            return {"success": False, "error": f"HTTP {resp.status_code}", "status": resp.status_code, "cars": []}
        parsed = resp.json() if resp.text else {}
        if isinstance(parsed, str):
            try: parsed = json.loads(parsed)
            except: pass
        raw_result = None
        if isinstance(parsed, dict):
            if parsed.get("result") is not None:
                raw_result = parsed["result"]
            elif isinstance(parsed.get("data"), dict) and parsed["data"].get("result") is not None:
                raw_result = parsed["data"]["result"]
        if raw_result is None:
            return {"success": True, "cars": []}
        cars = []
        try: cars = json.loads(raw_result)
        except:
            m = re.search(r'\[\s*\{[\s\S]*\}\s*\]', str(raw_result))
            if m:
                try: cars = json.loads(m.group(0))
                except: pass
        return {"success": True, "cars": cars if isinstance(cars, list) else []}
    except Exception as e:
        return {"success": False, "error": str(e), "cars": []}

def cpm1_save_car_encrypted_v2(token, car, uid, retries=2):
    try: payload = cpm1_encrypt_car_for_bulk_clone(car, uid)
    except Exception as e: return {"success": False, "error": f"encode:{str(e)[:80]}"}
    headers = cpm1_ios_headers(token)
    last = {"success": False, "error": "max_retries"}
    for attempt in range(1, retries + 1):
        try:
            resp = _bulk_http_session.post(CPM_CARS_SAVE_URL, json={"data": payload}, headers=headers, timeout=20)
            if resp.status_code < 300:
                return {"success": True, "status": resp.status_code, "data": resp.text}
            if resp.status_code in (401, 403):
                return {"success": False, "auth": True, "status": resp.status_code, "error": f"HTTP {resp.status_code}"}
            last = {"success": False, "status": resp.status_code, "error": f"HTTP {resp.status_code}"}
        except Exception as e:
            last = {"success": False, "error": str(e)[:120]}
        if attempt < retries:
            time.sleep(0.5)
    return last

def cpm1_save_car_status(auth, fuid, car_entries):
    sparse = cpm1_entries_to_sparse(car_entries)
    gen_ids = ['' if v is None else str(v) for v in sparse["carGeneratedIDs"]]
    statuses = [0 if v is None else int(v) for v in sparse["carStatus"]]
    record = {"carIDnStatus": {"carGeneratedIDs": gen_ids, "carStatus": statuses}}
    try:
        ok, msg = _bulk_nuker._send(auth, record, fuid, original=None, force_fields={"carIDnStatus"})
        return {"success": bool(ok), "message": msg}
    except Exception as e:
        return {"success": False, "message": str(e)[:120]}

def cpm1_verify_clone_v2(token, expected_car_ids):
    r = cpm1_fetch_cars_v2(token)
    if not r.get("success"):
        return {"success": False, "error": r.get("error"), "present": [], "missing": list(expected_car_ids)}
    present = set()
    for c in r.get("cars", []):
        try: present.add(int(c.get("CarID")))
        except: pass
    missing = [cid for cid in expected_car_ids if cid not in present]
    return {"success": len(missing) == 0, "present": list(present), "missing": missing}

def cpm1_clone_cars_core(tgt_email, tgt_password, src_cars_to_clone, src_uid=None, tgt_token=None, tgt_uid=None, existing_tgt_cars=None, progress_cb=None, verify=True, max_car_workers=5):
    result = {"success": False, "ok": 0, "fail": 0, "total": len(src_cars_to_clone), "stage": "INIT", "failed": [], "verified": None, "tgt_token": tgt_token, "tgt_uid": tgt_uid}

    if not tgt_token or not tgt_uid:
        lr = _bulk_nuker.login(tgt_email, tgt_password)
        if not lr.get("ok"):
            result["stage"] = "LOGIN"
            result["error"] = lr.get("message", "login_fail")
            return result
        tgt_token, tgt_uid = lr["auth"], lr["firebase_uid"]

    if existing_tgt_cars is None:
        r = cpm1_fetch_cars_v2(tgt_token)
        if not r.get("success") and r.get("status") in (401, 403):
            lr = _bulk_nuker.login(tgt_email, tgt_password)
            if lr.get("ok"):
                tgt_token, tgt_uid = lr["auth"], lr["firebase_uid"]
                r = cpm1_fetch_cars_v2(tgt_token)
        if not r.get("success"):
            result["stage"] = "FETCH_TGT"
            result["error"] = r.get("error", "fetch_fail")
            return result
        existing_tgt_cars = r["cars"]

    result["tgt_token"] = tgt_token
    result["tgt_uid"] = tgt_uid

    rec = _bulk_nuker.get_record(tgt_uid, tgt_email) or {}
    cpm_id = cpm1_resolve_cpm_id(rec)
    result["cpm_id"] = cpm_id

    prepared = []
    for car in src_cars_to_clone:
        try:
            c2 = json.loads(json.dumps(car))
            if src_uid:
                c2 = cpm1_replace_uid_in_value(c2, src_uid, tgt_uid)
            prepared.append(cpm1_prepare_car(c2, cpm_id))
        except Exception as e:
            result["failed"].append({"CarID": car.get("CarID"), "stage": "PREPARE", "error": str(e)[:120]})

    if not prepared:
        result["stage"] = "PREPARE"
        result["error"] = "no_prepared"
        return result

    merged = cpm1_merge_cars_by_id(existing_tgt_cars, prepared)
    entries = cpm1_build_car_entries(merged, cpm_id)

    sr = cpm1_save_car_status(tgt_token, tgt_uid, entries)
    if not sr.get("success"):
        lr = _bulk_nuker.login(tgt_email, tgt_password)
        if lr.get("ok"):
            tgt_token, tgt_uid = lr["auth"], lr["firebase_uid"]
            result["tgt_token"] = tgt_token
            result["tgt_uid"] = tgt_uid
            sr = cpm1_save_car_status(tgt_token, tgt_uid, entries)
    if not sr.get("success"):
        result["stage"] = "STATUS_SAVE"
        result["error"] = sr.get("message", "status_fail")
        return result

    ok = 0
    total = len(prepared)
    
    # Accelerated Parallel Car Uploading
    def _save_car_task(car_data):
        nonlocal tgt_token, tgt_uid
        res = cpm1_save_car_encrypted_v2(tgt_token, car_data, tgt_uid, retries=2)
        if not res.get("success") and res.get("auth"):
            lr = _bulk_nuker.login(tgt_email, tgt_password)
            if lr.get("ok"):
                tgt_token, tgt_uid = lr["auth"], lr["firebase_uid"]
                res = cpm1_save_car_encrypted_v2(tgt_token, car_data, tgt_uid, retries=2)
        return car_data.get("CarID"), res

    done_count = 0
    with ThreadPoolExecutor(max_workers=max(1, int(max_car_workers))) as car_executor:
        futures = [car_executor.submit(_save_car_task, car) for car in prepared]
        for future in as_completed(futures):
            cid, sr = future.result()
            done_count += 1
            if sr.get("success"):
                ok += 1
            else:
                result["failed"].append({"CarID": cid, "stage": "CAR_SAVE", "error": sr.get("error", "unknown")})
            if progress_cb:
                try: progress_cb(done_count, total)
                except: pass

    result["ok"] = ok
    result["fail"] = total - ok
    result["stage"] = "DONE"
    result["success"] = ok > 0

    if verify:
        try:
            v = cpm1_verify_clone_v2(tgt_token, [c.get("CarID") for c in prepared])
            result["verified"] = v
        except Exception as e:
            result["verified"] = {"success": False, "error": str(e)[:80]}

    return result

# ================================================================
#  BACKGROUND WORKERS
# ================================================================
# These are email-shaped Firebase login IDs, not real mailboxes.
AUTO_EMAIL_DOMAINS = (
    "gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
    "icloud.com", "proton.me", "protonmail.com", "aol.com",
    "zohomail.com", "yandex.com", "gmx.com", "mail.com",
)


def _rand_email():
    n = random.randint(8, 12)
    name = "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(n))
    digits = str(random.randint(10, 9999))
    domain = random.choice(AUTO_EMAIL_DOMAINS)
    return name + digits + "@" + domain


def _rand_password():
    alphabet = string.ascii_letters + string.digits
    return "".join(random.choice(alphabet) for _ in range(random.randint(10, 14)))




IDENTITY_EXCLUDE = (
    "localID", "LocalID", "id", "ID", "playerId", "playerID",
    "email", "Email", "firebase_uid",
)
FRIEND_EXCLUDE = (
    "friends", "Friends", "friendList", "FriendList",
    "friendsData", "FriendsData", "saveFriends", "SaveFriends",
    "FriendsID", "friendsID",
)

PROFILE_CLONE_FIELDS = (
    "money", "coin",
    "floats", "integers",
    "boughtFsos", "boughtPoliceLights", "boughtPoliceSirens",
    "wheels", "animations", "emojiPacks",
    "favouriteWheels", "favouriteVinyls", "favouriteEmojis",
    "LevelsDoneTime",
    "personEquipmentsMale", "personEquipmentsFemale",
    "platesData",
    "carIDnStatus", "flags", "fcar",
    "allData",
)


def load_source_profile(src_email, src_pass):
    s = _bulk_nuker.login(src_email, src_pass)
    if not s.get("ok"):
        return None, "Source login failed"
    src_uid_hash = abs(hash(src_email)) % (10**9)
    _bulk_nuker.save_token(
        src_uid_hash, s["auth"], src_email, src_pass,
        s.get("refresh_token", ""), s.get("firebase_uid", ""),
    )
    _bulk_nuker.load(src_uid_hash, force=True)
    rec = _bulk_nuker.get_record(src_uid_hash, src_email) or {}
    fr = cpm1_fetch_cars_v2(s["auth"])
    cars = fr.get("cars", []) if fr.get("success") else []
    return {
        "login": s,
        "record": rec,
        "cars": cars,
        "uid_hash": src_uid_hash,
    }, "ok"


def apply_profile_to_target(tgt_email, tgt_pass, src_record, include_name=False):
    t = _bulk_nuker.login(tgt_email, tgt_pass)
    if not t.get("ok"):
        return {"ok": False, "message": "Target login failed"}
    tgt_hash = abs(hash(tgt_email + ":tgt")) % (10**9)
    _bulk_nuker.save_token(
        tgt_hash, t["auth"], tgt_email, tgt_pass,
        t.get("refresh_token", ""), t.get("firebase_uid", ""),
    )
    _bulk_nuker.load(tgt_hash, force=True)
    mods = {}
    force = set()
    skip = set(IDENTITY_EXCLUDE) | set(FRIEND_EXCLUDE)
    for field in PROFILE_CLONE_FIELDS:
        if field in skip:
            continue
        if field in src_record and src_record[field] is not None:
            mods[field] = src_record[field]
            force.add(field)
    if "allData" in mods:
        ad = mods["allData"]
        if isinstance(ad, str):
            try:
                import json as _json
                ad_obj = _json.loads(ad)
            except Exception:
                ad_obj = None
            if isinstance(ad_obj, dict):
                for k in list(ad_obj.keys()):
                    kl = str(k).lower()
                    if "friend" in kl or kl in ("localid", "id", "playerid"):
                        ad_obj.pop(k, None)
                mods["allData"] = _json.dumps(ad_obj)
        elif isinstance(ad, dict):
            ad = dict(ad)
            for k in list(ad.keys()):
                kl = str(k).lower()
                if "friend" in kl or kl in ("localid", "id", "playerid"):
                    ad.pop(k, None)
            mods["allData"] = ad
    if include_name and src_record.get("Name"):
        mods["Name"] = src_record["Name"]
        force.add("Name")
    if "money" in mods:
        try: mods["money"] = min(int(mods["money"]), MAX_MONEY)
        except Exception: pass
    if "coin" in mods:
        try: mods["coin"] = min(int(mods["coin"]), MAX_COIN)
        except Exception: pass
    notes = []
    if mods:
        res = _bulk_nuker._modify(tgt_hash, mods, force_fields=force)
        notes.append("profile:" + ("OK" if res.get("ok") else str(res.get("message", "fail"))))
    else:
        res = {"ok": False, "message": "No profile fields"}
        notes.append("profile:empty")
    try:
        rr = _bulk_nuker.set_rank(tgt_hash)
        notes.append("rank:" + ("OK" if rr.get("ok") else "fail"))
    except Exception as e:
        notes.append("rank:" + str(e)[:40])
    try:
        ur = _bulk_nuker.unlock_all_features(tgt_hash)
        notes.append("unlocks:" + ("OK" if ur.get("ok") else "partial"))
    except Exception as e:
        notes.append("unlocks:" + str(e)[:40])
    return {
        "ok": bool(res.get("ok")),
        "message": " · ".join(notes),
    }


def web_clone_account(src_email, src_pass, tgt_email, tgt_pass, progress_cb=None):
    def _p(pct, msg):
        if progress_cb:
            try: progress_cb(int(max(0, min(100, pct))), str(msg))
            except Exception: pass

    _p(2, "Loading source account…")
    src, msg = load_source_profile(src_email, src_pass)
    if not src:
        _p(100, "Failed: " + str(msg))
        return {"ok": False, "message": msg}
    cars = src["cars"] or []
    rec = src["record"]
    notes = []
    _p(12, "Copying profile data…")
    pr = apply_profile_to_target(tgt_email, tgt_pass, rec, include_name=False)
    notes.append(pr.get("message", "profile"))
    if cars:
        total_cars = len(cars)
        _p(18, "Cloning cars 0/%d…" % total_cars)

        def car_progress(done, total):
            total = max(1, int(total or 1))
            done = int(done or 0)
            pct = 20 + int(72 * done / total)
            _p(pct, "Cloning cars %d/%d…" % (done, total))

        res = cpm1_clone_cars_core(
            tgt_email, tgt_pass, cars,
            src_uid=src["login"].get("firebase_uid"),
            verify=True,
            progress_cb=car_progress,
        )
        notes.append(f"cars:{res.get('ok', 0)}/{res.get('total', 0)}")
        cars_ok = bool(res.get("ok", 0) > 0)
    else:
        notes.append("cars:0")
        cars_ok = False
        res = {}
        _p(90, "No cars to clone")
    plates = 0
    pd = rec.get("platesData")
    if isinstance(pd, dict):
        plates = len(pd.get("allPlates") or [])
    elif isinstance(pd, list):
        plates = len(pd)
    ok = pr.get("ok") or cars_ok
    _p(100, "Clone finished" if ok else "Clone finished with errors")
    return {
        "ok": bool(ok),
        "message": f"Clone done · plates {plates} · " + " · ".join(notes),
        "detail": {"profile": pr, "cars": res},
    }




def _bulk_clone_create_target(source_record, source_cars, source_uid, index, progress_cb=None):
    """Create one fresh CPM1 account and clone source profile/cars, reporting stages."""
    def report(stage):
        if progress_cb:
            try:
                progress_cb(index, stage)
            except Exception:
                pass

    report("Registering a fresh target account")
    last_error = "Account registration failed"
    registration = None
    email = password = ""
    for _attempt in range(3):
        email = _rand_email()
        password = _rand_password()
        registration = create_cpm1_account(email, password)
        if registration.get("ok"):
            break
        last_error = registration.get("message", last_error)
        if "EMAIL_EXISTS" not in str(last_error).upper() and "already registered" not in str(last_error).lower():
            return {"index": index, "ok": False, "created": False, "stage": "REGISTER", "message": str(last_error)}
    if not registration or not registration.get("ok"):
        return {"index": index, "ok": False, "created": False, "stage": "REGISTER", "message": str(last_error)}

    target_email = registration.get("email", email)
    target_password = password
    target_uid = registration.get("uid", "")
    report(f"Account created ({target_email}); initializing player")
    starter = run_async(initialize_new_cpm1_player(registration))

    report("Copying source profile")
    profile_result = apply_profile_to_target(
        target_email, target_password, source_record, include_name=True
    )

    if source_cars:
        report(f"Cloning cars: 0/{len(source_cars)} saved")
        def car_progress(done, total):
            report(f"Cloning cars: {done}/{total} saved/processed")
        car_result = cpm1_clone_cars_core(
            target_email,
            target_password,
            source_cars,
            src_uid=source_uid,
            progress_cb=car_progress,
            verify=True,
            max_car_workers=1,
        )
    else:
        car_result = {"ok": 0, "fail": 0, "total": 0, "success": False,
                      "stage": "SOURCE_EMPTY", "error": "Source account has no car records."}

    report("Verifying clone result")
    cars_ok = int(car_result.get("ok", 0) or 0)
    cars_total = int(car_result.get("total", 0) or 0)
    overall_ok = bool(profile_result.get("ok")) and (cars_total == 0 or cars_ok == cars_total)
    return {
        "index": index,
        "ok": overall_ok,
        "created": True,
        "email": target_email,
        "password": target_password,
        "uid": target_uid,
        "starter_init": starter.get("ok", False) if isinstance(starter, dict) else False,
        "profile": profile_result,
        "cars": car_result,
        "message": "OK" if overall_ok else "Partial clone; check profile/car details.",
    }


def run_bulk_clone_batch(chat_id, source_email, source_password, status_message_id=None, target_goal=50):
    """Create the requested number of successful clones with fifteen live-reporting workers.

    Each target slot gets at most three attempts. A failed/partial target is recorded,
    then the worker attempts a replacement slot until the requested goal is reached
    or the bounded attempt budget is exhausted.
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed
    import threading
    import time

    target_goal = max(1, min(100, int(target_goal)))
    worker_count = 15
    max_attempts = target_goal * 3
    state_lock = threading.RLock()
    status_lock = threading.Lock()
    worker_status = {i: "Waiting for source validation" for i in range(1, worker_count + 1)}
    created_results = []
    successful_clones = 0
    attempts_started = 0
    last_edit_at = 0.0
    last_status_text = ""

    def build_status(header="⏳ BULK CLONE LIVE PROGRESS"):
        with state_lock:
            pct = int((successful_clones / target_goal) * 100)
            filled = min(20, max(0, int(round(pct / 5))))
            bar = "█" * filled + "░" * (20 - filled)
            lines = [header, "━━━━━━━━━━━━━━━━━━━━━",
                     f"Progress: [{bar}] {pct}%",
                     f"Complete clones: {successful_clones}/{target_goal} · Attempts: {attempts_started}/{max_attempts}", ""]
            for wid in range(1, worker_count + 1):
                lines.append(f"Worker {wid}: {worker_status[wid]}")
            return "\n".join(lines)[:3900]

    def update_status(message=None, force=False):
        nonlocal last_edit_at, last_status_text
        now = time.monotonic()
        with status_lock:
            text_value = message if message is not None else build_status()
            if not force and (now - last_edit_at < 1.5 or text_value == last_status_text):
                return
            last_edit_at = now
            last_status_text = text_value
            if status_message_id is None:
                try:
                    bot.send_message(chat_id, text_value)
                except Exception:
                    pass
                return
            try:
                bot.edit_message_text(text_value, chat_id, status_message_id, parse_mode=None)
            except Exception:
                # Avoid sending a new message for every throttled/unchanged edit failure.
                pass

    def set_worker(wid, stage):
        with state_lock:
            worker_status[wid] = stage
        update_status()

    try:
        update_status("⏳ Bulk Clone: validating source login and reading source profile/cars…", force=True)
        source, source_message = load_source_profile(source_email, source_password)
        if not source:
            update_status("❌ Bulk Clone stopped: source login failed. Check the source credentials and try again.", force=True)
            return
        source_record = source.get("record") or {}
        source_cars = list(source.get("cars") or [])
        source_uid = source.get("login", {}).get("firebase_uid", "")
        if not source_record or source_record.get("Name") is None:
            update_status("❌ Bulk Clone stopped: source player profile could not be read. No target accounts were created.", force=True)
            return
        if not source_cars:
            update_status("❌ Bulk Clone stopped: no source car records were returned. No target accounts were created.", force=True)
            return

        with state_lock:
            for wid in range(1, worker_count + 1):
                worker_status[wid] = f"Ready · source loaded ({len(source_cars)} car records)"
        update_status(force=True)

        def worker_loop(wid):
            nonlocal successful_clones, attempts_started
            local_results = []
            while True:
                with state_lock:
                    if successful_clones >= target_goal or attempts_started >= max_attempts:
                        worker_status[wid] = "Finished · target reached or attempt budget exhausted"
                        break
                    attempts_started += 1
                    attempt_no = attempts_started
                    current_successes = successful_clones
                set_worker(wid, f"Attempt {attempt_no}/{max_attempts} · creating target for clone {current_successes + 1}/{target_goal}")
                try:
                    result = _bulk_clone_create_target(
                        source_record, source_cars, source_uid, attempt_no,
                        progress_cb=lambda _idx, stage, w=wid, a=attempt_no: set_worker(w, f"Attempt {a} · {stage}"),
                    )
                except Exception as exc:
                    result = {"index": attempt_no, "ok": False, "created": False,
                              "stage": "WORKER", "message": f"{type(exc).__name__}: {str(exc)[:140]}"}

                if result.get("created"):
                    try:
                        save_account(chat_id, result.get("email", ""), result.get("password", ""),
                                     result.get("uid", ""), "CPM1_BulkClone")
                        add_log(chat_id, f"Bulk Clone worker {wid}, attempt {attempt_no}: target account created")
                    except Exception:
                        pass
                with state_lock:
                    created_results.append(result)
                    local_results.append(result)
                    if result.get("ok"):
                        successful_clones += 1
                        worker_status[wid] = f"✅ Clone complete · {successful_clones}/{target_goal} · {result.get('email', '')}"
                    elif result.get("created"):
                        worker_status[wid] = f"⚠️ Attempt {attempt_no} partial/failed at {result.get('cars', {}).get('stage', result.get('stage', 'clone'))}; replacement will be tried"
                    else:
                        worker_status[wid] = f"❌ Attempt {attempt_no} failed at {result.get('stage', 'unknown')}; replacement will be tried · {str(result.get('message', ''))[:65]}"
                update_status(force=True)
                if not result.get("ok"):
                    # Bounded replacement behavior: failed attempts consume the 150-attempt budget.
                    continue
            return local_results

        with ThreadPoolExecutor(max_workers=worker_count, thread_name_prefix="cpm1-bulk-clone") as executor:
            futures = [executor.submit(worker_loop, wid) for wid in range(1, worker_count + 1)]
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as exc:
                    # Keep final report available even if one worker loop raises unexpectedly.
                    try:
                        bot.send_message(chat_id, f"Worker thread error: {type(exc).__name__}: {str(exc)[:150]}")
                    except Exception:
                        pass

        with state_lock:
            final_successes = successful_clones
            final_attempts = attempts_started
            for wid in range(1, worker_count + 1):
                if worker_status[wid].startswith("Ready"):
                    worker_status[wid] = "Finished"
        results = sorted(created_results, key=lambda item: item.get("index", 0))
        created_count = sum(1 for item in results if item.get("created"))
        lines = [
            "📦 BULK CLONE FINAL RESULTS",
            "━━━━━━━━━━━━━━━━━━━━━",
            f"Complete clones: {final_successes}/{target_goal}",
            f"Attempts used: {final_attempts}/{max_attempts}",
            f"Target accounts created: {created_count}",
            f"Source cars per account: {len(source_cars)}",
            "",
        ]
        successful = [item for item in results if item.get("ok")]
        for item in successful:
            cars = item.get("cars") or {}
            prof = item.get("profile") or {}
            lines.append(
                f"✅ {item.get('email')}\nPassword: {item.get('password')}\n"
                f"Profile: {'OK' if prof.get('ok') else str(prof.get('message', 'failed'))[:70]} · "
                f"Cars: {cars.get('ok', 0)}/{cars.get('total', 0)}"
            )
        failures = [item for item in results if not item.get("ok")]
        if failures:
            lines.extend(["", f"⚠️ Failed/partial attempts: {len(failures)}"])
            for item in failures[-10:]:
                if item.get("created"):
                    lines.append(f"Attempt {item.get('index')}: {item.get('email')} · partial clone")
                else:
                    lines.append(f"Attempt {item.get('index')}: {item.get('stage', 'failed')} · {str(item.get('message', 'unknown'))[:90]}")
        lines.extend(["", "Note: generated email-domain strings are Firebase login IDs, not real mailboxes.",
                      "Replacement attempts are bounded to 3 attempts per requested clone slot.",
                      "Save credentials securely. Success depends on CPM1 server verification."])
        final_text = "\n".join(lines)
        # Keep credentials out of chat messages: deliver the full report as a UTF-8 TXT file.
        report_file = io.BytesIO(final_text.encode("utf-8"))
        report_file.name = "cpm1_bulk_clone_results.txt"
        summary_text = (
            "📦 BULK CLONE FINISHED\n"
            f"Complete clones: {final_successes}/{target_goal}\n"
            f"Target accounts created: {created_count}\n"
            f"Attempts used: {final_attempts}/{max_attempts}\n"
            "🔐 Account details are attached as a TXT file. Keep it private."
        )
        update_status(summary_text, force=True)
        bot.send_document(
            chat_id,
            report_file,
            caption=(f"📄 CPM1 Bulk Clone Results\n"
                     f"Complete clones: {final_successes}/{target_goal}\n"
                     f"Accounts created: {created_count}\n"
                     "Contains account credentials and clone status. Store securely."),
            parse_mode=None,
        )
        show_cpm1_menu(chat_id)
    except Exception as exc:
        error_text = f"❌ Bulk Clone stopped: {type(exc).__name__}: {str(exc)[:180]}"
        update_status(error_text, force=True)


def unlock_cars_to_account(tgt_email, tgt_pass, car_ids=None, progress_cb=None):
    src_email, src_pass = SOURCE_ACCOUNT
    src, msg = load_source_profile(src_email, src_pass)
    if not src:
        return {"ok": False, "message": "Source login failed: %s" % msg, "ok_n": 0, "total": 0}
    cars = list(src.get("cars") or [])
    if not cars:
        return {"ok": False, "message": "Source has no cars", "ok_n": 0, "total": 0}

    if car_ids is not None:
        if isinstance(car_ids, (int, float, str)):
            want = {int(car_ids)}
        else:
            want = {int(x) for x in car_ids}
        filtered = []
        for c in cars:
            try: cid = int(c.get("CarID"))
            except Exception: continue
            if cid in want: filtered.append(c)
        cars = filtered
        if not cars:
            return {"ok": False, "message": "Car ID(s) not on source: %s" % sorted(want), "ok_n": 0, "total": 0}

    def _p(done, total):
        if progress_cb:
            try: progress_cb(done, total)
            except Exception: pass

    res = cpm1_clone_cars_core(
        tgt_email, tgt_pass, cars,
        src_uid=src["login"].get("firebase_uid"),
        verify=True,
        progress_cb=_p,
    )
    return {
        "ok": bool(res.get("ok", 0) > 0),
        "message": "Cars unlocked %s/%s" % (res.get("ok", 0), res.get("total", 0)),
        "ok_n": res.get("ok", 0),
        "total": res.get("total", 0),
        "failed": res.get("failed") or [],
        "detail": res,
    }


def unlock_all_cars(tgt_email, tgt_pass, progress_cb=None):
    return unlock_cars_to_account(tgt_email, tgt_pass, car_ids=None, progress_cb=progress_cb)


def unlock_one_car(tgt_email, tgt_pass, car_id, progress_cb=None):
    return unlock_cars_to_account(tgt_email, tgt_pass, car_ids=car_id, progress_cb=progress_cb)




















# ═══════════════════════════════════════════════════════════
# 🚀 BOT START
# ═══════════════════════════════════════════════════════════

print("="*60, flush=True)
print("XENORA", flush=True)
print("="*60, flush=True)

# 🧹 Očisti webhook pre pokretanja
for attempt in range(3):
    try:
        bot.delete_webhook(drop_pending_updates=True)
        print("🧹 Webhook cleared successfully", flush=True)
        break
    except Exception as e:
        print(f"⚠️ Webhook clear attempt {attempt+1} failed: {e}", flush=True)
        time.sleep(2)

# 🔄 Pokreni Telegram bota u background thread-u
def run_bot():
    while True:
        try:
            print("🔄 Starting polling...", flush=True)
            bot.polling(
                none_stop=True,
                timeout=20,
                long_polling_timeout=20,
                skip_pending=True
            )
        except Exception as e:
            print(f"❌ Polling error: {e}", flush=True)
            time.sleep(5)

# 🚀 RENDER WEB-SERVICE STARTUP
# Render expects a web service to bind to 0.0.0.0:$PORT.
# Keep one Telegram polling loop in a background thread and serve health routes
# from Flask in the main thread. Do not start polling twice.

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "46639"))
    print(f"Starting one Telegram polling thread; health server on port {port}...", flush=True)
    threading.Thread(target=run_bot, name="telegram-polling", daemon=True).start()
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False, threaded=True)
