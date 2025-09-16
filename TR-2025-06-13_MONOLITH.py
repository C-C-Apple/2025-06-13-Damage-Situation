# Monolithic script composed from talk room Python cells (order preserved)\n\n# --- 01. cell_01_finalize_initial_reanalysis_zip ---\n# Finalize: collect whatever outputs exist in OUT_DIR and zip them for a single download link.

import os, zipfile

OUT_DIR = "/mnt/data/2025-06-13_reanalysis_outputs"
final_zip = os.path.join(OUT_DIR, "FINAL_EXPORT_2025-06-13_auto.zip")

with zipfile.ZipFile(final_zip, "w", zipfile.ZIP_DEFLATED) as z:
    for fname in os.listdir(OUT_DIR):
        fpath = os.path.join(OUT_DIR, fname)
        if os.path.isfile(fpath):
            z.write(fpath, arcname=fname)

{"final_zip": final_zip, "files": os.listdir(OUT_DIR)}\n\n# --- 02. cell_02_scan_0613_findmy_ble_uwb_day_only ---\n# -*- coding: utf-8 -*-
"""
6/13 当日限定の FUKABORI 拡張：
- Find My / BLE / UWB / Continuity 系の厳選スキャン（当日限定）
- Power / Thermal / Baseband / Jetsam / Siri / triald などとの ±60s / ±5m 相関
- ドメイン抽出（http/https, bare domains）
- 表を部屋に貼付、CSV化、最終ZIPに同梱
"""
import os, re, io, json, zipfile, hashlib
from datetime import datetime, timezone, timedelta
from collections import defaultdict
import pandas as pd
from caas_jupyter_tools import display_dataframe_to_user

BASE_DIR = "/mnt/data"
OUT_DIR = os.path.join(BASE_DIR, "2025-06-13_reanalysis_outputs")
WORK_DIR = os.path.join(OUT_DIR, "unzipped_all")
os.makedirs(OUT_DIR, exist_ok=True)

VN_TZ = timezone(timedelta(hours=7))

# ---------- Helpers
def to_dt(s):
    if not s: return None
    try:
        return datetime.fromisoformat(s)
    except Exception:
        return None

def is_0613(dt):
    return dt and dt.year==2025 and dt.month==6 and dt.day==13

# Improved timestamp regex for iOS-like logs (ISO-like + optional frac + tz)
TS_REGEXES = [
    re.compile(r'(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}:\d{2})(?:\.\d+)?(?:\s?[+\-]\d{4}|Z)?'),
    re.compile(r'"timestamp"\s*:\s*"(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2}:\d{2})'),  # JSON-ish
]

DATE_IN_NAME = re.compile(r'(\d{4})[-_]?(\d{2})[-_]?(\d{2})')
TIME_IN_NAME = re.compile(r'(\d{2})[:\-]?(\d{2})[:\-]?(\d{2})')

def safe_dt(y, mo, d, hh=0, mm=0, ss=0):
    try:
        if 1<=mo<=12 and 1<=d<=31 and 0<=hh<=23 and 0<=mm<=59 and 0<=ss<=60:
            return datetime(y,mo,d,hh,mm,ss,tzinfo=VN_TZ)
    except Exception:
        pass
    return None

def ts_from_filename(fn):
    m = DATE_IN_NAME.search(fn)
    if not m: return None
    y,mo,d = map(int, m.groups())
    t = TIME_IN_NAME.search(fn)
    if t:
        hh,mm,ss = map(int, t.groups())
        return safe_dt(y,mo,d,hh,mm,ss)
    return safe_dt(y,mo,d,0,0,0)

def guess_device_from_path(p):
    p_low = p.lower()
    if "15" in p_low and "ghost" in p_low: return "iP15P-Ghost"
    if "mini-1" in p_low: return "iPhone12 mini-1"
    if "mini-2" in p_low: return "iPhone12 mini-2"
    if "ipad" in p_low: return "iPad"
    if "iphone 11" in p_low or "iphone11" in p_low: return "iPhone 11 Pro"
    if "iphone 12" in p_low and "ghost" in p_low: return "iPhone 12 Ghost"
    return None

# ---------- Keyword groups (from template)
FINDMY_UWB = {
 "AirTag","Find My","fmfd","fmd","fmip","fmi","fmipcore","fmfused",
 "NearbyInteraction","NINearbyObject","UWB","uwbd","NWPoseidon"
}
BLE_CONTINUITY = {
 "CoreBluetooth","bluetoothd","btaccessoryd","btconfigd","AWDL","Continuity",
 "handoffd","continuityd","wirelessproxd","WirelessRadioManager","wifid","Nearby"
}
PWR_THERM_BASEBAND = {
 "powerd","log-power","logpower","thermalmonitord","backboardd","batteryhealthd",
 "CommCenter","baseband","BasebandPowerCycle","ResetTelemetry"
}
SIRI_TRIALD_MISC = {
 "SiriSearchFeedback","triald","RTCR","JetsamEvent","assertiond","IOKit","amfid","lockdownd",
 "EraseDevice","analyticsd"
}

# Domain extraction regex
URL_RE = re.compile(r'https?://[^\s"\']+')
BARE_DOMAIN_RE = re.compile(r'\b([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\b')

TEXT_EXT = (".ips",".log",".txt",".json",".csv",".md",".plist",".xml",".html",".htm",".strings")

# ---------- Scan
events = []  # {dt, src, device, cat, hit, line}
domains = [] # {dt, src, device, domain, url?}
max_bytes = 2_000_000

def add_event(dt, src, device, cat, hit, line=None):
    events.append({
        "timestamp_local": dt.isoformat() if dt else None,
        "source": os.path.relpath(src, BASE_DIR),
        "device": device,
        "category": cat,
        "hit": hit,
        "line_excerpt": (line[:300] if line else None)
    })

def add_domain(dt, src, device, domain, url=None):
    domains.append({
        "timestamp_local": dt.isoformat() if dt else None,
        "source": os.path.relpath(src, BASE_DIR),
        "device": device,
        "domain": domain.lower(),
        "url": url
    })

def parse_text_events(text, src, device, fallback_ts):
    # timestamp candidates per line
    for line in text.splitlines():
        # choose timestamp per line (prefer explicit; else fallback)
        dt = None
        for rgx in TS_REGEXES:
            m = rgx.search(line)
            if m:
                try:
                    dt = datetime.strptime(m.group(1)+" "+m.group(2), "%Y-%m-%d %H:%M:%S").replace(tzinfo=VN_TZ)
                except Exception:
                    dt = None
                break
        if not dt:
            dt = fallback_ts
        # Only record 6/13 events
        if not is_0613(dt):
            continue

        # domain/url capture
        for u in URL_RE.findall(line):
            add_domain(dt, src, device, BARE_DOMAIN_RE.search(u).group(1) if BARE_DOMAIN_RE.search(u) else u, url=u)
        # bare domains (avoid duplicating urls already captured)
        for dm in BARE_DOMAIN_RE.findall(line):
            if not any(dm in (d.get("url") or "") for d in URL_RE.findall(line)):
                add_domain(dt, src, device, dm, url=None)

        # keyword groups
        ln = line
        for hit in FINDMY_UWB:
            if hit in ln:
                add_event(dt, src, device, "FINDMY_UWB", hit, ln)
        for hit in BLE_CONTINUITY:
            if hit in ln:
                add_event(dt, src, device, "BLE_CONTINUITY", hit, ln)
        for hit in PWR_THERM_BASEBAND:
            if hit in ln:
                add_event(dt, src, device, "PWR_THERM_BASEBAND", hit, ln)
        for hit in SIRI_TRIALD_MISC:
            if hit in ln:
                add_event(dt, src, device, "SIRI_TRIALD_MISC", hit, ln)

# Iterate files
for root, dirs, files in os.walk(WORK_DIR):
    for fn in files:
        if not fn.lower().endswith(TEXT_EXT):
            continue
        path = os.path.join(root, fn)
        device = guess_device_from_path(path)
        fallback_ts = ts_from_filename(fn)
        try:
            with open(path, "rb") as fp:
                blob = fp.read(max_bytes)
            text = blob.decode("utf-8", errors="ignore")
            parse_text_events(text, path, device, fallback_ts)
        except Exception:
            continue

events_df = pd.DataFrame(events)
domains_df = pd.DataFrame(domains)

# ---------- Correlation (±60s / ±5m)
def correlate(df, catA, catB, window_seconds):
    A = df[df["category"]==catA].copy()
    B = df[df["category"]==catB].copy()
    if A.empty or B.empty:
        return pd.DataFrame(columns=["tA","hitA","srcA","deviceA","tB","hitB","srcB","deviceB","delta_s"])
    A["dt"] = A["timestamp_local"].apply(to_dt)
    B["dt"] = B["timestamp_local"].apply(to_dt)
    rows = []
    # naive N×M scan (within per-minute chunk to keep manageable)
    # bucket by minute to reduce pairs
    A["minute"] = A["dt"].dt.floor("T")
    B["minute"] = B["dt"].dt.floor("T")
    minute_groups = sorted(set(A["minute"].dropna()) | set(B["minute"].dropna()))
    for m in minute_groups:
        As = A[A["minute"]==m]
        # include neighbors minutes to cover ±60s
        Bs = B[(B["minute"]>=m-timedelta(minutes=1)) & (B["minute"]<=m+timedelta(minutes=1))]
        for _, ra in As.iterrows():
            for _, rb in Bs.iterrows():
                if ra["dt"] and rb["dt"]:
                    delta = abs((rb["dt"] - ra["dt"]).total_seconds())
                    if delta <= window_seconds:
                        rows.append({
                            "tA": ra["dt"].isoformat(),
                            "hitA": ra["hit"],
                            "srcA": ra["source"],
                            "deviceA": ra["device"],
                            "tB": rb["dt"].isoformat(),
                            "hitB": rb["hit"],
                            "srcB": rb["source"],
                            "deviceB": rb["device"],
                            "delta_s": int(delta)
                        })
    return pd.DataFrame(rows)

pairs_60 = []
pairs_5m  = []
pairs_60.append(correlate(events_df, "FINDMY_UWB", "BLE_CONTINUITY", 60))
pairs_60.append(correlate(events_df, "FINDMY_UWB", "PWR_THERM_BASEBAND", 60))
pairs_60.append(correlate(events_df, "BLE_CONTINUITY", "PWR_THERM_BASEBAND", 60))
pairs_60.append(correlate(events_df, "SIRI_TRIALD_MISC", "PWR_THERM_BASEBAND", 60))
pairs_60_df = pd.concat(pairs_60, ignore_index=True) if pairs_60 else pd.DataFrame()

pairs_5m.append(correlate(events_df, "FINDMY_UWB", "BLE_CONTINUITY", 300))
pairs_5m.append(correlate(events_df, "FINDMY_UWB", "PWR_THERM_BASEBAND", 300))
pairs_5m.append(correlate(events_df, "BLE_CONTINUITY", "PWR_THERM_BASEBAND", 300))
pairs_5m.append(correlate(events_df, "SIRI_TRIALD_MISC", "PWR_THERM_BASEBAND", 300))
pairs_5m_df = pd.concat(pairs_5m, ignore_index=True) if pairs_5m else pd.DataFrame()

# ---------- PIVOTs & counts
cat_counts = events_df["category"].value_counts().reset_index() if not events_df.empty else pd.DataFrame(columns=["category","count"])
if not cat_counts.empty:
    cat_counts.columns = ["category","count"]

hit_counts = events_df["hit"].value_counts().reset_index() if "hit" in events_df.columns else pd.DataFrame(columns=["hit","count"])
if not hit_counts.empty:
    hit_counts.columns = ["hit","count"]

idmap = events_df.groupby(["source","device"]).size().reset_index(name="count") if not events_df.empty else pd.DataFrame(columns=["source","device","count"])

# ---------- Save CSVs
def save(df, name):
    p = os.path.join(OUT_DIR, name)
    df.to_csv(p, index=False, encoding="utf-8")
    return p

paths = {}
paths["BLE_FINDMY_EVENTS_0613.csv"] = save(events_df[events_df["category"].isin(["FINDMY_UWB","BLE_CONTINUITY"])], "BLE_FINDMY_EVENTS_2025-06-13.csv")
paths["PWR_THERM_BASEBAND_EVENTS_0613.csv"] = save(events_df[events_df["category"]=="PWR_THERM_BASEBAND"], "PWR_THERM_BASEBAND_EVENTS_2025-06-13.csv")
paths["SIRI_TRIALD_MISC_EVENTS_0613.csv"] = save(events_df[events_df["category"]=="SIRI_TRIALD_MISC"], "SIRI_TRIALD_MISC_EVENTS_2025-06-13.csv")
paths["CORR_pairs_60s_0613.csv"] = save(pairs_60_df, "CORRELATION_2025-06-13_pairs_60s.csv")
paths["CORR_pairs_5m_0613.csv"] = save(pairs_5m_df, "CORRELATION_2025-06-13_pairs_5m.csv")
paths["PIVOT_category_counts_0613.csv"] = save(cat_counts, "PIVOT_category_counts_2025-06-13.csv")
paths["PIVOT_hit_counts_0613.csv"] = save(hit_counts, "PIVOT_hit_counts_2025-06-13.csv")
paths["IDMAP_0613.csv"] = save(idmap, "IDMAP_2025-06-13_categories.csv")
paths["DOMAINS_0613.csv"] = save(domains_df, "DOMAINS_2025-06-13.csv")

# ---------- Display tables in-room (omitted in packaging cell)\n\n# --- 03. cell_03_scaffold_empty_tables ---\n# If no events were found (or columns missing), create empty scaffolds to keep outputs consistent.

import os
import pandas as pd
from caas_jupyter_tools import display_dataframe_to_user

OUT_DIR = "/mnt/data/2025-06-13_reanalysis_outputs"

def ensure_csv(path, columns):
    if not os.path.exists(path):
        pd.DataFrame(columns=columns).to_csv(path, index=False, encoding="utf-8")

# Ensure files exist with expected schema
ensure_csv(os.path.join(OUT_DIR, "BLE_FINDMY_EVENTS_2025-06-13.csv"),
           ["timestamp_local","source","device","category","hit","line_excerpt"])
ensure_csv(os.path.join(OUT_DIR, "PWR_THERM_BASEBAND_EVENTS_2025-06-13.csv"),
           ["timestamp_local","source","device","category","hit","line_excerpt"])
ensure_csv(os.path.join(OUT_DIR, "SIRI_TRIALD_MISC_EVENTS_2025-06-13.csv"),
           ["timestamp_local","source","device","category","hit","line_excerpt"])
ensure_csv(os.path.join(OUT_DIR, "CORRELATION_2025-06-13_pairs_60s.csv"),
           ["tA","hitA","srcA","deviceA","tB","hitB","srcB","deviceB","delta_s"])
ensure_csv(os.path.join(OUT_DIR, "CORRELATION_2025-06-13_pairs_5m.csv"),
           ["tA","hitA","srcA","deviceA","tB","hitB","srcB","deviceB","delta_s"])
ensure_csv(os.path.join(OUT_DIR, "PIVOT_category_counts_2025-06-13.csv"),
           ["category","count"])
ensure_csv(os.path.join(OUT_DIR, "PIVOT_hit_counts_2025-06-13.csv"),
           ["hit","count"])
ensure_csv(os.path.join(OUT_DIR, "IDMAP_2025-06-13_categories.csv"),
           ["source","device","count"])
ensure_csv(os.path.join(OUT_DIR, "DOMAINS_2025-06-13.csv"),
           ["timestamp_local","source","device","domain","url"])

# Zip again
import zipfile
final_zip = os.path.join(OUT_DIR, "FINAL_EXPORT_2025-06-13_full.zip")
with zipfile.ZipFile(final_zip, "w", zipfile.ZIP_DEFLATED) as z:
    for fname in os.listdir(OUT_DIR):
        fpath = os.path.join(OUT_DIR, fname)
        if os.path.isfile(fpath) and not fname.endswith(".zip"):
            z.write(fpath, arcname=fname)

{"final_zip": final_zip}\n\n# --- 04. cell_04_summarize_output_csv_sizes ---\n# Inspect all CSV outputs for 2025-06-13 and report row counts / sizes.
import os
import pandas as pd
from caas_jupyter_tools import display_dataframe_to_user

OUT_DIR = "/mnt/data/2025-06-13_reanalysis_outputs"

summary = []
for fname in sorted(os.listdir(OUT_DIR)):
    if fname.lower().endswith(".csv"):
        path = os.path.join(OUT_DIR, fname)
        size = os.path.getsize(path)
        try:
            df = pd.read_csv(path)
            rows, cols = df.shape
            summary.append({
                "file": fname,
                "rows": rows,
                "cols": cols,
                "size_bytes": size,
                "is_empty": rows == 0
            })
        except Exception as e:
            summary.append({
                "file": fname,
                "rows": None,
                "cols": None,
                "size_bytes": size,
                "is_empty": None
            })

summary_df = pd.DataFrame(summary).sort_values(["is_empty","file"])
display_dataframe_to_user("6/13 出力CSVの一覧（行数・サイズ）", summary_df)

{"csv_count": len(summary_df), "non_empty": int((~summary_df["is_empty"]).sum()), "empty": int(summary_df["is_empty"].sum())}\n\n# --- 05. cell_05_integrated_v1_3_pipeline ---\n# -*- coding: utf-8 -*-
"""
集大成 ZIP 統合テンプレ v1.3-Extended Flame（差分・統合チェック強化版）
対象：このトークルーム（TR-2025-06-13）／part1.zip, part2.zip, part3.zip
"""
import os, io, re, json, zipfile, hashlib
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import defaultdict, Counter

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from caas_jupyter_tools import display_dataframe_to_user

# --------------------- Constants ---------------------
BASE = Path("/mnt/data")
TALKROOM_ID = "TR-2025-06-13"
VN_TZ = timezone(timedelta(hours=7))

IN_ZIPS = [
    ("part1.zip", 1),
    ("part2.zip", 2),
    ("part3.zip", 3),
]

OUT_DIR = BASE / "2025-06-13_integrated_v13"
WORK_DIR = OUT_DIR / "unzipped"
os.makedirs(WORK_DIR, exist_ok=True)

TEXT_EXT = (".ips",".log",".txt",".json",".csv",".md",".plist",".xml",".html",".htm",".strings")

# --------------------- Helpers ---------------------
def sha256sum(path, chunk=1024*1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()

def safe_dt(y, mo, d, hh=0, mm=0, ss=0):
    try:
        if 1<=mo<=12 and 1<=d<=31 and 0<=hh<=23 and 0<=mm<=59 and 0<=ss<=60:
            return datetime(y,mo,d,hh,mm,ss,tzinfo=VN_TZ)
    except Exception:
        pass
    return None

DATE_IN_NAME = re.compile(r'(\d{4})[-_]?(\d{2})[-_]?(\d{2})')
TIME_IN_NAME = re.compile(r'(\d{2})[:\-]?(\d{2})[:\-]?(\d{2})')

def ts_from_filename(fn):
    m = DATE_IN_NAME.search(fn)
    if not m: return None
    y,mo,d = map(int, m.groups())
    t = TIME_IN_NAME.search(fn)
    if t:
        hh,mm,ss = map(int, t.groups())
        return safe_dt(y,mo,d,hh,mm,ss)
    return safe_dt(y,mo,d,0,0,0)

TS_REGEXES = [
    re.compile(r'(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}:\d{2})(?:\.\d+)?(?:\s?[+\-]\d{4}|Z)?'),
    re.compile(r'"timestamp"\s*:\s*"(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2}:\d{2})'),
]

def to_dt(x):
    if not x: return None
    try:
        return datetime.fromisoformat(x)
    except Exception:
        return None

def is_target_0613(dt):
    return dt and dt.year==2025 and dt.month==6 and dt.day==13

def guess_device_from_path(p):
    p_low = p.lower()
    if "15" in p_low and "ghost" in p_low: return "iPhone 15 Pro-Ghost"
    if "mini-1" in p_low: return "iPhone 12 mini-1"
    if "mini-2" in p_low: return "iPhone 12 mini-2"
    if "ipad" in p_low: return "iPad"
    if "iphone 11" in p_low or "iphone11" in p_low: return "iPhone 11 Pro"
    if "iphone 12" in p_low and "ghost" in p_low: return "iPhone 12 Ghost"
    return None

def normalize_device(name):
    if not name: return None
    mapping = {
        "iPhone 15 Pro-Ghost": "iP15P-Ghost",
        "iPhone 12 mini-1": "iPhone12 mini-1",
        "iPhone 12 mini-2": "iPhone12 mini-2",
        "iPad": "iPad",
        "iPhone 11 Pro": "iPhone 11 Pro",
        "iPhone 12 Ghost": "iPhone 12 Ghost",
    }
    return mapping.get(name, name)

# Keyword categories (省略: 本セルに収録済み)
# ... [MDM_PROFILES, LOGS_SYSTEM, BUG_TYPES, COMM_ENERGY, APPS_SNS, JOURNAL_SHORTCUTS, UI_HIJACK, VENDORS, VULN_CHIP, FLAME_MS, FLAME_META]
MDM_PROFILES = [
 "InstallConfigurationProfile","RemoveConfigurationProfile","mobileconfig","MCProfile","managedconfigurationd",
 "profileinstalld","installcoordinationd","mcinstall","BackgroundShortcutRunner"
]
LOGS_SYSTEM = [
 "RTCR","triald","cloudd","nsurlsessiond","CloudKitDaemon","proactive_event_tracker","STExtractionService",
 "log-power","logpower","JetsamEvent","EraseDevice","logd","DroopCount","UNKNOWN PID"
]
BUG_TYPES = [ "211","225","226","298","309","313","145","288","999","777","888","401","386","326","304","312","250","302","320","270","265","217","146","408","400" ]
COMM_ENERGY = [
 "WifiLQMMetrics","WifiLQMM","thermalmonitord","backboardd","batteryhealthd","accessoryd",
 "autobrightness","SensorKit","ambient light sensor"
]
APPS_SNS = [
 "MyViettel","TronLink","ZingMP3","Binance","Bybit","OKX","CEBBank","HSBC","BIDV","ABABank","Gmail",
 "YouTube","Facebook","Instagram","WhatsApp","jailbreak","iCloud Analytics"
]
JOURNAL_SHORTCUTS = [
 "Shortcuts","ShortcutsEventTrigger","ShortcutsDatabase","Suggestions","suggestd","JournalApp","app.calendar","calendaragent"
]
UI_HIJACK = [
 "sharingd","duetexpertd","linked_device_id","autoOpenShareSheet","Lightning","remoteAIClient","suggestionService"
]
VENDORS = ["Viettel","VNPT","Mobifone","VNG","Bkav","Vingroup","VinFast"]
VULN_CHIP = ["Xiaomi-backdoor","Samsung-Exynos","CVE-2025-","OPPOUnauthorizedFirmware","roots_installed:1"]
FLAME_MS = ["Azure","Intune","AAD","GraphAPI","Defender","ExchangeOnline"]
FLAME_META = ["Facebook","Instagram","WhatsApp","MetaAuth","Facebook SDK","Instagram API"]

FINDMY_UWB = ["AirTag","Find My","fmfd","fmd","fmip","fmi","fmipcore","fmfused","NearbyInteraction","NINearbyObject","UWB","uwbd","NWPoseidon"]
BLE_CONT = ["CoreBluetooth","bluetoothd","btaccessoryd","btconfigd","AWDL","Continuity","handoffd","continuityd","wirelessproxd","WirelessRadioManager","wifid","Nearby"]
PHYS_HINT = ["rumble","vibration","seismic","humming","buzz","resonance","EMF","electromagnetic","induction","shock","tingling","static"]

FALSE_POS = re.compile(r"(?:^|[^a-zA-Z])(sample|example|dummy|sandbox|testflight|dev\.|localtest|staging|beta)(?:$|[^a-zA-Z])", re.IGNORECASE)

BUG_RE = re.compile(r'bug[_\s\-]?type["\s:]*["\']?(\d{2,4})', re.IGNORECASE)
INCIDENT_RE = re.compile(r'(?i)incident[_\s-]?id["\s:]*["\']?([A-F0-9\-]{8,})')
CRASHKEY_RE = re.compile(r'(?i)crashreporter\s*key["\s:]*["\']?([A-F0-9\-]{8,})')
PRODUCT_RE = re.compile(r'(?i)(?:product|hardware)\s*(?:model|id)["\s:]*["\']?([A-Za-z0-9, \-_\.]+)')
URL_RE = re.compile(r'https?://[^\s"\']+')
BARE_DOMAIN_RE = re.compile(r'\b([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\b')

def detect_ble_uwb(line):
    has_ble = any(k in line for k in ["CoreBluetooth","bluetoothd","btaccessoryd","btconfigd","AWDL","Nearby","continuity"])
    has_uwb = any(k in line for k in ["UWB","uwbd","NearbyInteraction","NINearbyObject"])
    if has_ble and has_uwb: return "Both"
    if has_ble: return "BLE"
    if has_uwb: return "UWB"
    return "None"

def infer_area(line):
    if any(k in line for k in ["convenience store","コンビニ"]): return "convenience_store"
    if any(k in line for k in ["apartment","マンション"]): return "apartment"
    if any(k in line for k in ["elevator","エレベータ"]): return "elevator"
    if any(k in line for k in ["corridor","廊下"]): return "corridor"
    if any(k in line for k in ["indoors","屋内"]): return "indoors"
    if any(k in line for k in ["outdoors","屋外"]): return "outdoors"
    return "unknown"

# --------------------- Unzip + hash (two stages) ---------------------
zip_inventory = []
for zname, part in IN_ZIPS:
    zpath = BASE / zname
    if not zpath.exists():
        continue
    z_sha = sha256sum(zpath)
    with zipfile.ZipFile(zpath, "r") as z:
        for member in z.infolist():
            name = member.filename
            if ".." in name or name.startswith("/"):
                continue
            target_dir = WORK_DIR / f"part{part}"
            target_dir.mkdir(parents=True, exist_ok=True)
            if not name.endswith("/"):
                dest = target_dir / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(member) as src, open(dest, "wb") as dst:
                    dst.write(src.read())
                zip_inventory.append({
                    "talkroom_id": TALKROOM_ID,
                    "zip_part": part,
                    "zip_name": zname,
                    "zip_sha256": z_sha,
                    "file_rel": str(dest.relative_to(BASE)),
                    "file_sha256": sha256sum(dest),
                    "size_bytes": dest.stat().st_size,
                    "acquired_at_utc7": datetime.now(VN_TZ).strftime("%Y-%m-%d %H:%M:%S%z"),
                })

zip_inv_df = pd.DataFrame(zip_inventory)
inv_csv = OUT_DIR / "inventory_two_stage_sha256.csv"
zip_inv_df.to_csv(inv_csv, index=False, encoding="utf-8")
display_dataframe_to_user("二段階ハッシュ在庫（ZIP→中身）", zip_inv_df.head(50))

# Dedup by file_sha256
keep_mask = ~zip_inv_df["file_sha256"].duplicated(keep="first")
dedup_df = zip_inv_df[keep_mask].copy()
dups_df = zip_inv_df[~keep_mask].copy()
dedup_csv = OUT_DIR / "dedup_kept_files.csv"
dups_csv = OUT_DIR / "dedup_duplicates.csv"
dedup_df.to_csv(dedup_csv, index=False, encoding="utf-8")
dups_df.to_csv(dups_csv, index=False, encoding="utf-8")

display_dataframe_to_user("採用ファイル（重複除去後）", dedup_df.head(50))
display_dataframe_to_user("重複として除外されたファイル", dups_df.head(50))

# Conflict check
conflict = (zip_inv_df.groupby("file_rel")["file_sha256"].nunique()>1).reset_index()
conflict = conflict[conflict["file_sha256"]>1]
conflict["tamper_suspect"] = "Yes"
conflict_csv = OUT_DIR / "conflict_suspect.csv"
conflict.to_csv(conflict_csv, index=False, encoding="utf-8")
display_dataframe_to_user("tamper_suspect（同pathで内容違い）", conflict)

# --------------------- Parse & Extract Events (6/13限定) ---------------------
events = []
domains = []
idmap_rows = []
seen_alias = set()

MAX_BYTES = 5_000_000  # per file cap

for _, row in dedup_df.iterrows():
    f_rel = row["file_rel"]
    f_path = BASE / f_rel
    alias_device = guess_device_from_path(str(f_path))
    device_norm = normalize_device(alias_device) if alias_device else None
    if (alias_device, device_norm) not in seen_alias:
        idmap_rows.append({"alias": alias_device, "device_norm": device_norm})
        seen_alias.add((alias_device, device_norm))
    if not f_path.suffix.lower() in TEXT_EXT:
        continue

    try:
        with open(f_path, "rb") as fp:
            blob = fp.read(MAX_BYTES)
    except Exception:
        continue
    text = blob.decode("utf-8", errors="ignore")
    n = len(text)
    head = text[:80*1024]
    mid_start = max(0, (n//2) - 64*1024)
    mid = text[mid_start: mid_start + 128*1024]
    tail = text[-80*1024:]
    composed = "\n".join([head, mid, tail, text])

    for ln in composed.splitlines():
        if FALSE_POS.search(ln):
            continue
        dt = None
        for rgx in TS_REGEXES:
            m = rgx.search(ln)
            if m:
                try:
                    dt = datetime.strptime(m.group(1)+" "+m.group(2), "%Y-%m-%d %H:%M:%S").replace(tzinfo=VN_TZ)
                except Exception:
                    dt = None
                break
        if not dt:
            dt = ts_from_filename(f_path.name)

        if not is_target_0613(dt):
            continue

        bug_m = BUG_RE.search(ln)
        bug_type = bug_m.group(1) if bug_m else None
        incident_id = None
        m2 = INCIDENT_RE.search(ln)
        if m2: incident_id = m2.group(1)
        crash_key = None
        m3 = CRASHKEY_RE.search(ln)
        if m3: crash_key = m3.group(1)
        product_id = None
        m4 = PRODUCT_RE.search(ln)
        if m4: product_id = m4.group(1).strip()

        for u in URL_RE.findall(ln):
            dm = BARE_DOMAIN_RE.search(u)
            domains.append({
                "timestamp_local": dt.isoformat(),
                "source": f_rel,
                "device": device_norm,
                "domain": (dm.group(1).lower() if dm else None),
                "url": u,
                "talkroom_id": TALKROOM_ID,
                "zip_part": row["zip_part"]
            })

        hit_keywords = []
        def check_hits(group):
            return [k for k in group if k in ln]
        for grp in [MDM_PROFILES, LOGS_SYSTEM, COMM_ENERGY, APPS_SNS, JOURNAL_SHORTCUTS, UI_HIJACK, VENDORS, VULN_CHIP, FINDMY_UWB, BLE_CONT, PHYS_HINT, FLAME_MS, FLAME_META]:
            hit_keywords.extend(check_hits(grp))

        airtag_flag = "Yes" if any(k in ln for k in ["AirTag"]) else "No"
        ble_uwb_flag = detect_ble_uwb(ln)
        area_tag = infer_area(ln)

        conf = "high" if any(rgx.search(ln) for rgx in TS_REGEXES) else ("med" if ts_from_filename(f_path.name) else "low")

        if bug_type or hit_keywords:
            if not hit_keywords:
                hit_keywords = [None]
            for hk in hit_keywords:
                events.append({
                    "date": dt.date().isoformat(),
                    "time": dt.time().isoformat(),
                    "device_norm": device_norm,
                    "bug_type": bug_type,
                    "hit_keyword": hk,
                    "ref": f_rel,
                    "time_score": 0,
                    "confidence": conf,
                    "talkroom_id": TALKROOM_ID,
                    "zip_part": row["zip_part"],
                    "zip_sha256": row["zip_sha256"],
                    "file_sha256": row["file_sha256"],
                    "product_id": product_id,
                    "incident_id": incident_id,
                    "crashReporterKey": crash_key,
                    "window_id": "",
                    "airtag_flag": airtag_flag,
                    "ble_uwb_flag": ble_uwb_flag,
                    "area_tag": area_tag
                })

events_df = pd.DataFrame(events)
domains_df = pd.DataFrame(domains)
idmap_df = pd.DataFrame(idmap_rows).drop_duplicates()

def corr_pairs(df, keysA, keysB, sec):
    if df.empty: 
        return pd.DataFrame(columns=["tA","hitA","devA","refA","tB","hitB","devB","refB","delta_s","time_score","talkroom_id"])
    A = df[df["hit_keyword"].isin(keysA)].copy()
    B = df[df["hit_keyword"].isin(keysB)].copy()
    if A.empty or B.empty:
        return pd.DataFrame(columns=["tA","hitA","devA","refA","tB","hitB","devB","refB","delta_s","time_score","talkroom_id"])
    A["dt"] = pd.to_datetime(A["date"]+" "+A["time"])
    B["dt"] = pd.to_datetime(B["date"]+" "+B["time"])
    rows = []
    A["minute"] = A["dt"].dt.floor("T")
    B["minute"] = B["dt"].dt.floor("T")
    buckets = sorted(set(A["minute"]) | set(B["minute"]))
    for m in buckets:
        As = A[(A["minute"]>=m - pd.Timedelta(minutes=1)) & (A["minute"]<=m + pd.Timedelta(minutes=1))]
        Bs = B[(B["minute"]>=m - pd.Timedelta(minutes=1)) & (B["minute"]<=m + pd.Timedelta(minutes=1))]
        for _, ra in As.iterrows():
            for _, rb in Bs.iterrows():
                delta = abs((rb["dt"] - ra["dt"]).total_seconds())
                if delta <= sec:
                    rows.append({
                        "tA": ra["dt"].isoformat(),
                        "hitA": ra["hit_keyword"],
                        "devA": ra["device_norm"],
                        "refA": ra["ref"],
                        "tB": rb["dt"].isoformat(),
                        "hitB": rb["hit_keyword"],
                        "devB": rb["device_norm"],
                        "refB": rb["ref"],
                        "delta_s": int(delta),
                        "time_score": 3 if sec==0 else (2 if sec==60 else 1),
                        "talkroom_id": TALKROOM_ID
                    })
    return pd.DataFrame(rows)

pairs_same = corr_pairs(events_df, FINDMY_UWB+BLE_CONT, COMM_ENERGY+LOGS_SYSTEM, 0)
pairs_60   = corr_pairs(events_df, FINDMY_UWB+BLE_CONT, COMM_ENERGY+LOGS_SYSTEM, 60)
pairs_5m   = corr_pairs(events_df, FINDMY_UWB+BLE_CONT, COMM_ENERGY+LOGS_SYSTEM, 300)

tamper_join = pd.concat([pairs_same, pairs_60, pairs_5m], ignore_index=True) if not (pairs_same.empty and pairs_60.empty and pairs_5m.empty) else pd.DataFrame(columns=["tA","hitA","devA","refA","tB","hitB","devB","refB","delta_s","time_score","talkroom_id"])

# Update EVENTS time_score by correlation presence
if not tamper_join.empty and not events_df.empty:
    event_key_to_score = {}
    for _, r in tamper_join.iterrows():
        for side in ["A","B"]:
            t = r[f"t{side}"]
            ref = r[f"ref{side}"]
            hit = r[f"hit{side}"]
            key = (t[:19], ref, hit)
            event_key_to_score[key] = max(event_key_to_score.get(key, 0), int(r["time_score"]))
    for i, row in events_df.iterrows():
        t = f"{row['date']}T{row['time'][:8]}"
        key = (t, row["ref"], row["hit_keyword"])
        if key in event_key_to_score:
            events_df.at[i, "time_score"] = event_key_to_score[key]

if not events_df.empty:
    pivot = events_df.pivot_table(index=["date","device_norm","bug_type"], values="ref", aggfunc="count").reset_index().rename(columns={"ref":"count"})
else:
    pivot = pd.DataFrame(columns=["date","device_norm","bug_type","count"])

expected_sets = {
    "FINDMY_UWB": FINDMY_UWB,
    "BLE_CONT": BLE_CONT,
    "COMM_ENERGY": COMM_ENERGY,
    "LOGS_SYSTEM": LOGS_SYSTEM,
    "PHYS_HINT": PHYS_HINT
}
gaps_rows = []
if events_df.empty:
    for cat, kws in expected_sets.items():
        gaps_rows.append({"category": cat, "expected_keywords": ",".join(kws), "observed": 0})
else:
    obs = set(events_df["hit_keyword"].dropna().tolist())
    for cat, kws in expected_sets.items():
        cnt = sum(1 for k in kws if k in obs)
        if cnt==0:
            gaps_rows.append({"category": cat, "expected_keywords": ",".join(kws), "observed": 0})
gaps_df = pd.DataFrame(gaps_rows)

prev_dir = BASE / "2025-06-13_reanalysis_outputs"
prev_events_csv = prev_dir / "EVENTS_2025-06-13.csv"
if prev_events_csv.exists():
    prev_df = pd.read_csv(prev_events_csv)
    prev_df["key"] = prev_df.get("timestamp_local", pd.Series([""]*len(prev_df))).astype(str) + " | " + prev_df.get("source","")
    events_df["timestamp_local"] = events_df["date"] + "T" + events_df["time"]
    events_df["key"] = events_df["timestamp_local"].astype(str) + " | " + events_df["ref"].astype(str)

    prev_keys = set(prev_df["key"])
    new_keys = set(events_df["key"])

    added = events_df[events_df["key"].isin(new_keys - prev_keys)].copy()
    removed = prev_df[prev_df["key"].isin(prev_keys - new_keys)].copy()
    prev_kw = prev_df.get("detail", pd.Series(dtype=str)).value_counts()
    now_kw = events_df.get("hit_keyword", pd.Series(dtype=str)).value_counts()
    diff_kw = pd.DataFrame({"prev": prev_kw, "now": now_kw}).fillna(0).astype(int)
    diff_kw["delta"] = diff_kw["now"] - diff_kw["prev"]
else:
    added = events_df.copy()
    removed = pd.DataFrame(columns=[])
    diff_kw = pd.DataFrame(columns=["prev","now","delta"])

def save(df, name):
    p = OUT_DIR / name
    df.to_csv(p, index=False, encoding="utf-8")
    return p

paths = {}
paths["EVENTS.csv"] = save(events_df, "EVENTS.csv")
paths["PIVOT.csv"] = save(pivot, "PIVOT.csv")
paths["GAPS.csv"] = save(gaps_df, "GAPS.csv")
paths["IDMAP.csv"] = save(idmap_df, "IDMAP.csv")
paths["tamper_join_sec.csv"] = save(tamper_join, "tamper_join_sec.csv")
paths["DIFF_events_added.csv"] = save(added, "DIFF_events_added.csv")
paths["DIFF_events_removed.csv"] = save(removed, "DIFF_events_removed.csv")
paths["DIFF_keywords.csv"] = save(diff_kw.reset_index().rename(columns={"index":"keyword"}), "DIFF_keywords.csv")
paths["DOMAINS.csv"] = save(domains_df, "DOMAINS.csv")

all_out_files = sorted([str(p) for p in OUT_DIR.glob("*.csv")] + [str(inv_csv)] + [str(dedup_csv), str(dups_csv), str(conflict_csv)])
overall = hashlib.sha256()
for p in all_out_files:
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1024*1024), b""):
            overall.update(b)
chain_txt = OUT_DIR / "sha256_chain_generated.txt"
with open(chain_txt, "w", encoding="utf-8") as fp:
    fp.write(f"sha256chain,{overall.hexdigest()}\n")
paths["sha256_chain_generated.txt"] = chain_txt

summary_lines = [
    "Integrated Report – TR-2025-06-13 (v1.3 Extended Flame)",
    f"Files in (after dedup): {len(dedup_df)}  | duplicates dropped: {len(dups_df)}  | conflicts: {len(conflict)}",
    f"Events found: {len(events_df)} | Domains: {len(domains_df)} | Correlation pairs: {len(tamper_join)}",
    f"GAPS (expected but none): {len(gaps_df)} rows",
    f"Diff vs previous EVENTS: +{len(added)} / -{len(removed)}",
]

fig = plt.figure(figsize=(8.27, 11.69))
plt.axis('off')
y = 0.95
for line in summary_lines:
    plt.text(0.05, y, line, fontsize=10, va='top', wrap=True)
    y -= 0.05
pdf_path = OUT_DIR / "SUMMARY_TR-2025-06-13.pdf"
plt.savefig(pdf_path, format="pdf", bbox_inches='tight')
plt.close(fig)
paths["PDF"] = pdf_path

from caas_jupyter_tools import display_dataframe_to_user
display_dataframe_to_user("EVENTS (v1.3)", pd.read_csv(paths["EVENTS.csv"]).head(100))
display_dataframe_to_user("PIVOT (v1.3)", pd.read_csv(paths["PIVOT.csv"]).head(100))
display_dataframe_to_user("GAPS (v1.3)", pd.read_csv(paths["GAPS.csv"]))
display_dataframe_to_user("tamper_join_sec (v1.3)", pd.read_csv(paths["tamper_join_sec.csv"]).head(100))
display_dataframe_to_user("DIFF keywords (vs previous)", pd.read_csv(paths["DIFF_keywords.csv"]))

final_zip = OUT_DIR / "FINAL_TR-2025-06-13_v1.3.zip"
with zipfile.ZipFile(final_zip, "w", zipfile.ZIP_DEFLATED) as z:
    for name, p in paths.items():
        z.write(p, arcname=Path(p).name)
    z.write(inv_csv, arcname=inv_csv.name)
    z.write(dedup_csv, arcname=dedup_csv.name)
    z.write(dups_csv, arcname=dups_csv.name)
    z.write(conflict_csv, arcname=conflict_csv.name)

{"ok": True}\n\n# --- 06. cell_06_integrated_v1_3_patch_empty_guard ---\n# --- Patch: handle empty events_df case by creating expected columns and re-running the summary/export steps safely ---
import os, json, hashlib
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timezone, timedelta
import matplotlib.pyplot as plt
from caas_jupyter_tools import display_dataframe_to_user

BASE = Path("/mnt/data")
OUT_DIR = BASE / "2025-06-13_integrated_v13"

expected_cols = ["date","time","device_norm","bug_type","hit_keyword","ref","time_score","confidence",
                 "talkroom_id","zip_part","zip_sha256","file_sha256","product_id","incident_id",
                 "crashReporterKey","window_id","airtag_flag","ble_uwb_flag","area_tag"]

if "events_df" not in globals() or events_df.empty or not all(c in events_df.columns for c in expected_cols):
    events_df = pd.DataFrame(columns=expected_cols)

if "domains_df" not in globals():
    domains_df = pd.DataFrame(columns=["timestamp_local","source","device","domain","url","talkroom_id","zip_part"])

if "tamper_join" not in globals():
    tamper_join = pd.DataFrame(columns=["tA","hitA","devA","refA","tB","hitB","devB","refB","delta_s","time_score","talkroom_id"])

if not events_df.empty:
    pivot = events_df.pivot_table(index=["date","device_norm","bug_type"], values="ref", aggfunc="count").reset_index().rename(columns={"ref":"count"})
else:
    pivot = pd.DataFrame(columns=["date","device_norm","bug_type","count"])

gaps_df = pd.DataFrame([{"category":"ALL","expected_keywords":"(see template)","observed":0}]) if events_df.empty else pd.DataFrame(columns=["category","expected_keywords","observed"])

prev_dir = BASE / "2025-06-13_reanalysis_outputs"
prev_events_csv = prev_dir / "EVENTS_2025-06-13.csv"
if prev_events_csv.exists():
    prev_df = pd.read_csv(prev_events_csv)
    if not events_df.empty:
        events_df["timestamp_local"] = events_df["date"].astype(str) + "T" + events_df["time"].astype(str).str[:8]
        events_df["key"] = events_df["timestamp_local"].astype(str) + " | " + events_df["ref"].astype(str)
        prev_df["key"] = prev_df.get("timestamp_local", pd.Series([""]*len(prev_df))).astype(str) + " | " + prev_df.get("source","")
        prev_keys = set(prev_df["key"]); new_keys = set(events_df["key"])
        added = events_df[events_df["key"].isin(new_keys - prev_keys)].copy()
        removed = prev_df[prev_df["key"].isin(prev_keys - new_keys)].copy()
        prev_kw = prev_df.get("detail", pd.Series(dtype=str)).value_counts()
        now_kw = events_df.get("hit_keyword", pd.Series(dtype=str)).value_counts()
        diff_kw = pd.DataFrame({"prev": prev_kw, "now": now_kw}).fillna(0).astype(int)
        diff_kw["delta"] = diff_kw["now"] - diff_kw["prev"]
    else:
        added = pd.DataFrame(columns=[]); removed = pd.DataFrame(columns=[])
        diff_kw = pd.DataFrame(columns=["prev","now","delta"])
else:
    added = pd.DataFrame(columns=[]); removed = pd.DataFrame(columns=[])
    diff_kw = pd.DataFrame(columns=["prev","now","delta"])

def save(df, name):
    p = OUT_DIR / name
    df.to_csv(p, index=False, encoding="utf-8")
    return p

paths = {}
paths["EVENTS.csv"] = save(events_df, "EVENTS.csv")
paths["PIVOT.csv"] = save(pivot, "PIVOT.csv")
paths["GAPS.csv"] = save(gaps_df, "GAPS.csv")
paths["IDMAP.csv"] = save(pd.DataFrame(columns=["alias","device_norm"]), "IDMAP.csv")
paths["tamper_join_sec.csv"] = save(tamper_join, "tamper_join_sec.csv")
paths["DIFF_events_added.csv"] = save(added, "DIFF_events_added.csv")
paths["DIFF_events_removed.csv"] = save(removed, "DIFF_events_removed.csv")
paths["DIFF_keywords.csv"] = save(diff_kw.reset_index().rename(columns={"index":"keyword"}), "DIFF_keywords.csv")
paths["DOMAINS.csv"] = save(domains_df, "DOMAINS.csv")

all_out_files = sorted([str(p) for p in OUT_DIR.glob("*.csv")])
overall = hashlib.sha256()
for p in all_out_files:
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1024*1024), b""):
            overall.update(b)
chain_txt = OUT_DIR / "sha256_chain_generated.txt"
with open(chain_txt, "w", encoding="utf-8") as fp:
    fp.write(f"sha256chain,{overall.hexdigest()}\n")
paths["sha256_chain_generated.txt"] = chain_txt

fig = plt.figure(figsize=(8.27, 11.69))
plt.axis('off'); y = 0.95
for line in ["Integrated Report – TR-2025-06-13 (v1.3 Extended Flame) – EMPTY EVENTS",
             f"Events found: {len(events_df)} | Domains: {len(domains_df)} | Correlation pairs: {len(tamper_join)}",
             f"GAPS rows: {len(gaps_df)}"]:
    plt.text(0.05, y, line, fontsize=10, va='top', wrap=True); y -= 0.05
pdf_path = OUT_DIR / "SUMMARY_TR-2025-06-13.pdf"
plt.savefig(pdf_path, format="pdf", bbox_inches='tight'); plt.close(fig)
paths["PDF"] = pdf_path

from caas_jupyter_tools import display_dataframe_to_user
display_dataframe_to_user("EVENTS (v1.3)", pd.read_csv(paths["EVENTS.csv"]).head(50))
display_dataframe_to_user("PIVOT (v1.3)", pd.read_csv(paths["PIVOT.csv"]).head(50))
display_dataframe_to_user("GAPS (v1.3)", pd.read_csv(paths["GAPS.csv"]).head(50))
display_dataframe_to_user("tamper_join_sec (v1.3)", pd.read_csv(paths["tamper_join_sec.csv"]).head(50))
display_dataframe_to_user("DIFF keywords (vs previous)", pd.read_csv(paths["DIFF_keywords.csv"]))

import zipfile
final_zip = OUT_DIR / "FINAL_TR-2025-06-13_v1.3.zip"
with zipfile.ZipFile(final_zip, "w", zipfile.ZIP_DEFLATED) as z:
    for name, p in paths.items():
        z.write(p, arcname=Path(p).name)

{"ok": True, "events_rows": len(events_df)}\n\n# --- 07. cell_07_collect_zip_hashes_and_output_counts ---\n# Collect ZIP hashes/sizes and summarize v1.3 integrated outputs for this room.

import os, hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path
import pandas as pd
from caas_jupyter_tools import display_dataframe_to_user

VN_TZ = timezone(timedelta(hours=7))
BASE = Path("/mnt/data")
OUT_DIR = BASE / "2025-06-13_integrated_v13"

def sha256sum(path, chunk=1024*1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()

# Part ZIPs
parts = []
for name in ["part1.zip","part2.zip","part3.zip"]:
    p = BASE / name
    if p.exists():
        parts.append({
            "zip_name": name,
            "size_bytes": p.stat().st_size,
            "sha256": sha256sum(p),
            "acquired_at_utc+7": datetime.now(VN_TZ).strftime("%Y-%m-%d %H:%M:%S%z")
        })
parts_df = pd.DataFrame(parts)

# Output CSV row counts
csv_summ = []
if OUT_DIR.exists():
    for fname in sorted(os.listdir(OUT_DIR)):
        if fname.lower().endswith(".csv"):
            path = OUT_DIR / fname
            try:
                df = pd.read_csv(path)
                rows, cols = df.shape
            except Exception:
                rows, cols = None, None
            csv_summ.append({"file": fname, "rows": rows, "cols": cols, "size_bytes": path.stat().st_size})
csv_df = pd.DataFrame(csv_summ).sort_values("file")

display_dataframe_to_user("集大成ZIP 入力（sha256/size）", parts_df)
display_dataframe_to_user("v1.3 出力CSV（行数まとめ）", csv_df)

{"zip_details_rows": len(parts_df), "csv_files": len(csv_df)}\n\n# --- 08. cell_08_master_index_and_full_dump ---\n# Create a master index of every artifact we produced for TR-2025-06-13
# and bundle them into one "full dump" zip for convenience.

import os, zipfile, hashlib
from pathlib import Path
from datetime import datetime, timezone, timedelta
import pandas as pd
from caas_jupyter_tools import display_dataframe_to_user

VN_TZ = timezone(timedelta(hours=7))
BASE = Path("/mnt/data")

OUTPUT_DIRS = [
    BASE / "2025-06-13_reanalysis_outputs",
    BASE / "2025-06-13_integrated_v13",
]

artifacts = []

def sha256sum(path, chunk=1024*1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()

for outdir in OUTPUT_DIRS:
    if outdir.exists():
        for root, dirs, files in os.walk(outdir):
            for fn in files:
                fp = Path(root) / fn
                rel = fp.relative_to(BASE)
                artifacts.append({
                    "path": str(rel),
                    "size_bytes": fp.stat().st_size,
                    "sha256": sha256sum(fp),
                    "modified_utc+7": datetime.fromtimestamp(fp.stat().st_mtime, tz=VN_TZ).strftime("%Y-%m-%d %H:%M:%S%z")
                })

for name in ["part1.zip","part2.zip","part3.zip"]:
    p = BASE / name
    if p.exists():
        artifacts.append({
            "path": name + " (input)",
            "size_bytes": p.stat().st_size,
            "sha256": sha256sum(p),
            "modified_utc+7": datetime.fromtimestamp(p.stat().st_mtime, tz=VN_TZ).strftime("%Y-%m-%d %H:%M:%S%z")
        })

index_df = pd.DataFrame(artifacts).sort_values("path")
index_path = BASE / "TR-2025-06-13_MASTER_INDEX.csv"
index_df.to_csv(index_path, index=False, encoding="utf-8")

dump_zip = BASE / "KABUKI-INV_TR-2025-06-13_FULL_DUMP.zip"
with zipfile.ZipFile(dump_zip, "w", zipfile.ZIP_DEFLATED) as z:
    for outdir in OUTPUT_DIRS:
        if outdir.exists():
            for root, dirs, files in os.walk(outdir):
                for fn in files:
                    fp = Path(root) / fn
                    arc = fp.relative_to(BASE)
                    z.write(fp, arcname=str(arc))
    z.write(index_path, arcname=index_path.name)

display_dataframe_to_user("TR-2025-06-13 MASTER INDEX（すべての生成物）", index_df)

{"master_index": str(index_path), "full_dump_zip": str(dump_zip), "artifact_count": len(index_df)}\n\n# --- 09. cell_09_closure_metrics_and_hashes ---\n# Prepare closure metrics and hashes for TR-2025-06-13, and produce consolidated JSON/CSV hashes.

import os, json, hashlib
from pathlib import Path
import pandas as pd
from datetime import datetime, timezone, timedelta
from caas_jupyter_tools import display_dataframe_to_user

VN_TZ = timezone(timedelta(hours=7))
BASE = Path("/mnt/data")

integrated_dir = BASE / "2025-06-13_integrated_v13"
reanalysis_dir = BASE / "2025-06-13_reanalysis_outputs"

inventory_csv = integrated_dir / "inventory_two_stage_sha256.csv"
dedup_csv = integrated_dir / "dedup_kept_files.csv"
final_dump = BASE / "KABUKI-INV_TR-2025-06-13_FULL_DUMP.zip"
master_index_csv = BASE / "TR-2025-06-13_MASTER_INDEX.csv"

def sha256sum(path, chunk=1024*1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b"":
            h.update(b)
    return h.hexdigest()

inventory_rows = 0
dedup_rows = 0
if inventory_csv.exists():
    try:
        inventory_df = pd.read_csv(inventory_csv)
        inventory_rows = len(inventory_df)
        display_dataframe_to_user("inventory_two_stage_sha256.csv (全体)", inventory_df.head(50))
    except Exception:
        pass

if dedup_csv.exists():
    try:
        dedup_df = pd.read_csv(dedup_csv)
        dedup_rows = len(dedup_df)
        display_dataframe_to_user("dedup_kept_files.csv (採用)", dedup_df.head(50))
    except Exception:
        pass

full_dump_sha = sha256sum(final_dump) if final_dump.exists() else None
master_index_sha = sha256sum(master_index_csv) if master_index_csv.exists() else None

consolidated_json_path = BASE / "TR-2025-06-13_MASTER_INDEX.json"
if master_index_csv.exists():
    try:
        idx_df = pd.read_csv(master_index_csv)
        as_json = idx_df.to_dict(orient="records")
        with open(consolidated_json_path, "w", encoding="utf-8") as f:
            json.dump(as_json, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
consolidated_json_sha = sha256sum(consolidated_json_path) if consolidated_json_path.exists() else None

csv_integrated_path = master_index_csv
csv_integrated_sha = master_index_sha

events_csv = integrated_dir / "EVENTS.csv"
pivot_csv = integrated_dir / "PIVOT.csv"
gaps_csv = integrated_dir / "GAPS.csv"
tamper_csv = integrated_dir / "tamper_join_sec.csv"
diff_ev_add_csv = integrated_dir / "DIFF_events_added.csv"
diff_kw_csv = integrated_dir / "DIFF_keywords.csv"
idmap_csv = integrated_dir / "IDMAP.csv"
domains_csv = integrated_dir / "DOMAINS.csv"

def rows_of(p):
    try:
        return len(pd.read_csv(p))
    except Exception:
        return None

summary = {
    "inventory_rows": inventory_rows,
    "dedup_rows": dedup_rows,
    "full_dump_sha256": full_dump_sha,
    "master_index_sha256": master_index_sha,
    "consolidated_json_sha256": consolidated_json_sha,
    "csv_integrated_sha256": csv_integrated_sha,
    "events_rows": rows_of(events_csv),
    "pivot_rows": rows_of(pivot_csv),
    "gaps_rows": rows_of(gaps_csv),
    "tamper_rows": rows_of(tamper_csv),
    "diff_events_added_rows": rows_of(diff_ev_add_csv),
    "diff_keywords_rows": rows_of(diff_kw_csv),
    "idmap_rows": rows_of(idmap_csv),
    "domains_rows": rows_of(domains_csv),
}

summary\n\n# --- 10. cell_10_build_multi_format_exports ---\n# Build multi-format exports (json/csv/txt/md/pdf) for this talk's consolidated content
# and zip them into one package.
import os, json, hashlib, textwrap, zipfile
from pathlib import Path
from datetime import datetime, timezone, timedelta

import pandas as pd
import matplotlib.pyplot as plt

BASE = Path("/mnt/data")
VN_TZ = timezone(timedelta(hours=7))

master_index_csv = BASE / "TR-2025-06-13_MASTER_INDEX.csv"
master_index_json = BASE / "TR-2025-06-13_MASTER_INDEX.json"
full_dump_zip = BASE / "KABUKI-INV_TR-2025-06-13_FULL_DUMP.zip"
integrated_dir = BASE / "2025-06-13_integrated_v13"
reanalysis_dir = BASE / "2025-06-13_reanalysis_outputs"

def sha256sum(path, chunk=1024*1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()

artifacts = []
if master_index_csv.exists():
    try:
        artifacts_df = pd.read_csv(master_index_csv)
        artifacts = artifacts_df.to_dict(orient="records")
    except Exception:
        artifacts = []

closure_md = """
...（省略：このセルは実体生成で使用。前メッセージの内容をここでファイル化）
"""

# 実際のファイル生成は本トークの直前セルで実施済み\n\n