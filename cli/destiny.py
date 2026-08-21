#!/usr/bin/env python3
"""Persistent Destiny 2 CLI for Codex-friendly inventory access."""

import argparse
import getpass
import http.server
import json
import os
import secrets
import shutil
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

import perk_eval


API_ROOT = "https://www.bungie.net/Platform"
AUTH_URL = "https://www.bungie.net/en/OAuth/Authorize"
TOKEN_URL = f"{API_ROOT}/App/OAuth/Token/"
SERVICE = "codex-destiny-cli"
CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "destiny-cli"
CONFIG_PATH = CONFIG_DIR / "config.json"
SECRETS_PATH = CONFIG_DIR / "secrets.json"
LEGACY_PATH = Path.home() / ".config" / "bungie" / "credentials.json"
DEFAULT_MANIFEST = Path.home() / "Library" / "Application Support" / "dcli" / "manifest.sqlite3"
INVENTORY_COMPONENT_TYPES = (
    ("ProfileInventories", 102),
    ("Characters", 200),
    ("CharacterInventories", 201),
    ("CharacterEquipment", 205),
    ("ItemInstances", 300),
    ("ItemStats", 304),
    ("ItemSockets", 305),
)
CRAFTABLES_COMPONENT_TYPES = (("Craftables", 1300),)

# DestinyInventoryBucketDefinition hashes; see references/bungie-data.md.
POSTMASTER_BUCKET = 215593132  # Lost Items
WEAPON_BUCKETS = {
    1498876634,  # Kinetic Weapons
    2465295065,  # Energy Weapons
    953998645,  # Power Weapons
}
ARMOR_BUCKETS = {
    3448274439,  # Helmet
    3551918588,  # Gauntlets
    14239492,  # Chest Armor
    20886954,  # Leg Armor
    1585787867,  # Class Armor
}
CLASS_BY_TYPE = {0: "Titan", 1: "Hunter", 2: "Warlock", 3: "Any"}
DAMAGE_BY_TYPE = {1: "Kinetic", 2: "Arc", 3: "Solar", 4: "Void", 6: "Stasis", 7: "Strand"}
SKIP_PERKS = {
    "Default Shader",
    "Empty Catalyst Socket",
    "Empty Deepsight Socket",
    "Empty Memento Socket",
    "Empty Mod Socket",
    "Empty Weapon Level Boost Socket",
    "Empty Weapon Mod",
    "Kill Tracker",
    "Upgrade Masterwork",
    "Weapon Mod",
    "Crucible Tracker",
    "Unknown",
    "Shaped Weapon",
}


class DestinyError(RuntimeError):
    pass


def eprint(*parts):
    print(*parts, file=sys.stderr)


def read_json(path, default=None):
    if not path.exists():
        return default if default is not None else {}
    with path.open() as f:
        return json.load(f)


def write_json_private(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w") as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write("\n")
    os.chmod(tmp, 0o600)
    tmp.replace(path)


def keychain_available():
    return sys.platform == "darwin" and shutil.which("security")


def keychain_account(name):
    return name


def keychain_get(name):
    if not keychain_available():
        return None
    proc = subprocess.run(
        ["security", "find-generic-password", "-s", SERVICE, "-a", keychain_account(name), "-w"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if proc.returncode != 0:
        return None
    return proc.stdout.rstrip("\n")


def keychain_set(name, value):
    if not keychain_available():
        return False
    proc = subprocess.run(
        [
            "security",
            "add-generic-password",
            "-U",
            "-s",
            SERVICE,
            "-a",
            keychain_account(name),
            "-w",
            value,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    return proc.returncode == 0 and keychain_get(name) == value


def secret_get(name):
    value = keychain_get(name)
    if value:
        return value
    return read_json(SECRETS_PATH, {}).get(name)


def secret_set(name, value):
    if keychain_set(name, value):
        return
    data = read_json(SECRETS_PATH, {})
    data[name] = value
    write_json_private(SECRETS_PATH, data)


def load_config(require=True):
    cfg = read_json(CONFIG_PATH, {})
    if require and not cfg:
        raise DestinyError(f"Not configured. Run: destiny auth import-legacy or destiny auth login")
    return cfg


def save_config(cfg):
    public = {
        key: value
        for key, value in cfg.items()
        if key not in {"client_secret", "refresh_token", "access_token"}
    }
    write_json_private(CONFIG_PATH, public)


def update_config(**kwargs):
    cfg = load_config(require=False)
    cfg.update(kwargs)
    save_config(cfg)


def to_signed(value):
    return value - 2**32 if value > 2**31 else value


def request_json(url, method="GET", headers=None, data=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise DestinyError(f"HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise DestinyError(f"Network error: {exc}") from exc


def token_post(form, api_key=None):
    data = urllib.parse.urlencode(form).encode()
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    if api_key:
        headers["X-API-Key"] = api_key
    return request_json(TOKEN_URL, method="POST", headers=headers, data=data)


def save_token_response(data):
    now = int(time.time())
    if data.get("refresh_token"):
        secret_set("refresh_token", data["refresh_token"])
    if data.get("access_token"):
        secret_set("access_token", data["access_token"])
        update_config(access_expires_at=now + int(data.get("expires_in", 3600)) - 60)
    if data.get("refresh_expires_in"):
        update_config(refresh_expires_at=now + int(data["refresh_expires_in"]))
    if data.get("membership_id"):
        update_config(bungie_membership_id=data["membership_id"])


def refresh_access_token(force=False):
    cfg = load_config()
    access = secret_get("access_token")
    if access and not force and int(cfg.get("access_expires_at", 0)) > int(time.time()):
        return access

    refresh = secret_get("refresh_token")
    client_secret = secret_get("client_secret")
    if not refresh:
        raise DestinyError("No refresh token stored. Run: destiny auth login")
    if not client_secret:
        raise DestinyError("No client secret stored. Run: destiny auth login or destiny auth import-legacy")

    data = token_post(
        {
            "grant_type": "refresh_token",
            "refresh_token": refresh,
            "client_id": cfg["client_id"],
            "client_secret": client_secret,
        },
        api_key=cfg.get("api_key"),
    )
    if "access_token" not in data:
        raise DestinyError(f"Refresh failed: {json.dumps(data)}")
    save_token_response(data)
    return data["access_token"]


def api_get(path, query=None):
    cfg = load_config()
    token = refresh_access_token()
    url = f"{API_ROOT}{path}"
    if query:
        url += "?" + urllib.parse.urlencode(query)
    return request_json(url, headers={"X-API-Key": cfg["api_key"], "Authorization": f"Bearer {token}"})


def manifest_path():
    return Path(os.environ.get("DESTINY_MANIFEST", DEFAULT_MANIFEST))


def lookup_definition(cur, table, item_hash):
    cur.execute(f"SELECT json FROM {table} WHERE id = ?", (to_signed(int(item_hash)),))
    row = cur.fetchone()
    return json.loads(row[0]) if row else None


def profile_components(component_types=INVENTORY_COMPONENT_TYPES):
    return ",".join(str(value) for _, value in component_types)


def fetch_profile(component_types=INVENTORY_COMPONENT_TYPES):
    cfg = load_config()
    membership_type = cfg.get("membership_type")
    membership_id = cfg.get("membership_id")
    if not membership_type or not membership_id:
        raise DestinyError("Missing membership_type or membership_id in config.")
    return api_get(
        f"/Destiny2/{membership_type}/Profile/{membership_id}/",
        {"components": profile_components(component_types)},
    )


def character_filter(cfg, selected):
    chars = cfg.get("characters", {})
    if selected == "all":
        return set(chars.keys())
    selected = selected.lower()
    matched = {cid for cid, label in chars.items() if label.lower() == selected}
    if not matched:
        raise DestinyError(f"Unknown character '{selected}'. Known: {', '.join(chars.values()) or 'none'}")
    return matched


def load_inventory(selected="all"):
    cfg = load_config()
    path = manifest_path()
    if not path.exists():
        raise DestinyError(f"Manifest missing: {path}. Install/run dclim or set DESTINY_MANIFEST.")
    profile = fetch_profile().get("Response", {})
    selected_ids = character_filter(cfg, selected)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    try:
        return enrich_items(cfg, cur, profile, selected_ids)
    finally:
        conn.close()


def load_craftables(selected="all"):
    cfg = load_config()
    path = manifest_path()
    if not path.exists():
        raise DestinyError(f"Manifest missing: {path}. Install/run dclim or set DESTINY_MANIFEST.")
    profile = fetch_profile(CRAFTABLES_COMPONENT_TYPES).get("Response", {})
    selected_ids = character_filter(cfg, selected)
    character_data = profile.get("characterCraftables", {}).get("data", {})
    combined = {}

    for character_id in selected_ids:
        craftables = character_data.get(character_id, {}).get("craftables", {})
        for recipe_hash, state in craftables.items():
            recipe_hash = int(recipe_hash)
            row = combined.setdefault(
                recipe_hash,
                {
                    "recipeHash": recipe_hash,
                    "visible": False,
                    "unlocked": False,
                    "failedRequirementIndexes": set(),
                    "characterIds": set(),
                },
            )
            failed = state.get("failedRequirementIndexes", [])
            row["visible"] = row["visible"] or bool(state.get("visible"))
            row["unlocked"] = row["unlocked"] or (bool(state.get("visible")) and not failed)
            row["failedRequirementIndexes"].update(int(value) for value in failed)
            row["characterIds"].add(character_id)

    conn = sqlite3.connect(path)
    cur = conn.cursor()
    try:
        rows = []
        for recipe_hash, state in combined.items():
            recipe_definition = lookup_definition(cur, "DestinyInventoryItemDefinition", recipe_hash)
            if not recipe_definition:
                continue
            item_hash = recipe_definition.get("crafting", {}).get("outputItemHash", recipe_hash)
            definition = lookup_definition(cur, "DestinyInventoryItemDefinition", item_hash) or recipe_definition
            rows.append(
                {
                    "name": definition.get("displayProperties", {}).get("name", "Unknown"),
                    "type": definition.get("itemTypeDisplayName", ""),
                    "tier": definition.get("inventory", {}).get("tierTypeName", "Common"),
                    "recipeHash": recipe_hash,
                    "itemHash": item_hash,
                    "visible": state["visible"],
                    "unlocked": state["unlocked"],
                    "failedRequirementIndexes": sorted(state["failedRequirementIndexes"]),
                    "characters": sorted(cfg.get("characters", {}).get(cid, cid) for cid in state["characterIds"]),
                }
            )
    finally:
        conn.close()

    return sorted(rows, key=lambda row: (row["name"].lower(), row["itemHash"]))


def item_sources(profile, selected_ids):
    for item in profile.get("profileInventory", {}).get("data", {}).get("items", []):
        yield item, "vault", "Vault"
    inventories = profile.get("characterInventories", {}).get("data", {})
    equipment = profile.get("characterEquipment", {}).get("data", {})
    for cid in selected_ids:
        for item in equipment.get(cid, {}).get("items", []):
            yield item, "equipped", cid
        for item in inventories.get(cid, {}).get("items", []):
            location = "postmaster" if item.get("bucketHash") == POSTMASTER_BUCKET else "inventory"
            yield item, location, cid


def enrich_items(cfg, cur, profile, selected_ids):
    instances = profile.get("itemComponents", {}).get("instances", {}).get("data", {})
    stats_data = profile.get("itemComponents", {}).get("stats", {}).get("data", {})
    sockets_data = profile.get("itemComponents", {}).get("sockets", {}).get("data", {})
    character_names = cfg.get("characters", {})
    rows = []
    for item, location, owner in item_sources(profile, selected_ids):
        item_hash = item.get("itemHash")
        definition = lookup_definition(cur, "DestinyInventoryItemDefinition", item_hash)
        if not definition:
            continue
        iid = item.get("itemInstanceId", "")
        bucket = definition.get("inventory", {}).get("bucketTypeHash", 0)
        tier = definition.get("inventory", {}).get("tierTypeName", "Common")
        item_type = definition.get("itemTypeDisplayName", "")
        inst = instances.get(iid, {})
        state = int(item.get("state", 0))
        perks = resolve_perks(cur, sockets_data.get(iid, {}).get("sockets", []))
        row = {
            "name": definition.get("displayProperties", {}).get("name", "Unknown"),
            "type": item_type,
            "tier": tier,
            "class": CLASS_BY_TYPE.get(definition.get("classType", 3), "Any"),
            "owner": character_names.get(owner, owner),
            "location": location,
            "power": inst.get("primaryStat", {}).get("value", 0),
            "damage": DAMAGE_BY_TYPE.get(inst.get("damageType", 0), ""),
            "bucket": bucket,
            "itemHash": item_hash,
            "itemInstanceId": iid,
            "state": state,
            "locked": bool(state & 1),
            "masterworked": bool(state & 4),
            "crafted": bool(state & 8),
            "enhanced": bool(state & 32),
            "perks": perks,
            "stats": resolve_stats(stats_data.get(iid, {})),
        }
        row["kind"] = "weapon" if bucket in WEAPON_BUCKETS else "armor" if bucket in ARMOR_BUCKETS else "other"
        rows.append(row)
    return rows


def resolve_perks(cur, sockets):
    perks = []
    for socket in sockets:
        plug_hash = socket.get("plugHash")
        if not plug_hash:
            continue
        definition = lookup_definition(cur, "DestinyInventoryItemDefinition", plug_hash)
        if not definition:
            continue
        name = definition.get("displayProperties", {}).get("name", "")
        if name and name not in SKIP_PERKS and "Tracker" not in name and "Memento" not in name:
            perks.append(name)
    return perks


def resolve_stats(stats_component):
    names = {
        2996146975: "Mob",
        392767087: "Res",
        1943323491: "Rec",
        1735777505: "Dis",
        144602215: "Int",
        4244567218: "Str",
    }
    result = {}
    for stat_hash, value in stats_component.get("stats", {}).items():
        name = names.get(int(stat_hash))
        if name:
            result[name] = value.get("value", 0)
    return result


def cmd_import_legacy(_args):
    legacy = read_json(LEGACY_PATH, {})
    required = ["api_key", "client_id", "client_secret", "membership_type", "membership_id", "refresh_token"]
    missing = [key for key in required if not legacy.get(key)]
    if missing:
        raise DestinyError(f"Legacy credentials missing: {', '.join(missing)}")
    save_config(
        {
            "api_key": legacy["api_key"],
            "client_id": legacy["client_id"],
            "membership_type": legacy["membership_type"],
            "membership_id": legacy["membership_id"],
            "characters": legacy.get("characters", {}),
            "bungie_name": legacy.get("bungie_name"),
            "imported_from": str(LEGACY_PATH),
        }
    )
    secret_set("client_secret", legacy["client_secret"])
    secret_set("refresh_token", legacy["refresh_token"])
    print(f"Imported legacy Bungie credentials into {CONFIG_PATH}")
    print("Secrets stored in macOS Keychain when available, otherwise in the private fallback store.")


def cmd_auth_status(args):
    cfg = load_config(require=False)
    data = {
        "configured": bool(cfg),
        "config_path": str(CONFIG_PATH),
        "keychain_available": bool(keychain_available()),
        "has_client_secret": bool(secret_get("client_secret")),
        "has_refresh_token": bool(secret_get("refresh_token")),
        "has_access_token": bool(secret_get("access_token")),
        "access_expires_at": cfg.get("access_expires_at"),
        "refresh_expires_at": cfg.get("refresh_expires_at"),
        "membership_type": cfg.get("membership_type"),
        "membership_id": cfg.get("membership_id"),
        "characters": cfg.get("characters", {}),
        "manifest_exists": manifest_path().exists(),
        "manifest_path": str(manifest_path()),
    }
    if args.json:
        print(json.dumps(data, indent=2, sort_keys=True))
        return
    for key, value in data.items():
        print(f"{key}: {value}")


def cmd_auth_refresh(args):
    refresh_access_token(force=True)
    cfg = load_config()
    if args.json:
        print(json.dumps({"ok": True, "access_expires_at": cfg.get("access_expires_at"), "refresh_expires_at": cfg.get("refresh_expires_at")}, indent=2))
    else:
        print("Refreshed Bungie access token.")


def cmd_auth_login(args):
    cfg = load_config(require=False)
    api_key = args.api_key or cfg.get("api_key") or input("Bungie API key: ").strip()
    client_id = args.client_id or cfg.get("client_id") or input("Bungie OAuth client ID: ").strip()
    client_secret = (
        args.client_secret
        or secret_get("client_secret")
        or getpass.getpass("Bungie OAuth client secret: ").strip()
    )
    state = secrets.token_urlsafe(24)
    params = {"client_id": client_id, "response_type": "code", "state": state}
    if args.redirect_uri:
        params["redirect_uri"] = args.redirect_uri
    url = f"{AUTH_URL}?{urllib.parse.urlencode(params)}"
    print("Opening Bungie authorization URL in your browser.")
    print(url)
    if args.local_callback:
        code = run_local_callback(url, state, args.local_callback)
    else:
        webbrowser.open(url)
        code = input("Paste authorization code: ").strip()
    data = token_post(
        {"grant_type": "authorization_code", "code": code, "client_id": client_id, "client_secret": client_secret},
        api_key=api_key,
    )
    if "access_token" not in data:
        raise DestinyError(f"Login failed: {json.dumps(data)}")
    # Preserve membership and character mappings from a previous setup. The
    # original login flow replaced the entire public config with two keys.
    cfg.update({"api_key": api_key, "client_id": client_id})
    save_config(cfg)
    secret_set("client_secret", client_secret)
    save_token_response(data)
    print("Authenticated. Run 'destiny auth refresh' or 'destiny profile' to verify private API access.")


def run_local_callback(url, state, port):
    result = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *_):
            return

        def do_GET(self):
            query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            result["code"] = query.get("code", [""])[0]
            result["state"] = query.get("state", [""])[0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Destiny CLI authenticated. You can close this tab.")

    webbrowser.open(url)
    with http.server.HTTPServer(("127.0.0.1", port), Handler) as server:
        server.timeout = 180
        server.handle_request()
    if result.get("state") != state:
        raise DestinyError("OAuth state mismatch.")
    if not result.get("code"):
        raise DestinyError("No authorization code received.")
    return result["code"]


def cmd_profile(args):
    data = fetch_profile()
    print(json.dumps(data if args.raw else data.get("Response", {}), indent=2, sort_keys=True))


def filter_rows(rows, args):
    result = rows
    if args.location != "all":
        result = [row for row in result if row["location"] == args.location]
    if args.kind != "all":
        result = [row for row in result if row["kind"] == args.kind]
    if args.search:
        needle = args.search.lower()
        result = [row for row in result if needle in row["name"].lower() or needle in row["type"].lower()]
    return result


def cmd_inventory(args):
    rows = filter_rows(load_inventory(args.character), args)
    if args.json:
        print(json.dumps(rows[: args.limit] if args.limit else rows, indent=2, sort_keys=True))
        return
    print_table(rows[: args.limit] if args.limit else rows)


def cmd_craftables(args):
    rows = load_craftables(args.character)
    if not args.include_locked:
        rows = [row for row in rows if row["unlocked"]]
    if args.search:
        needle = args.search.lower()
        rows = [row for row in rows if needle in row["name"].lower() or needle in row["type"].lower()]
    if args.json:
        print(json.dumps(rows, indent=2, sort_keys=True))
        return
    if not rows:
        print("No matching craftable recipes found.")
        return
    for row in rows:
        status = "unlocked" if row["unlocked"] else "locked"
        print(f"{row['name']} [{row['type']}] hash={row['itemHash']} {status}")


def cmd_rolls(args):
    rows = load_inventory(args.character)
    if args.postmaster:
        rows = [row for row in rows if row["location"] == "postmaster"]
    if args.vault_only:
        rows = [row for row in rows if row["location"] == "vault"]
    weapons = [row for row in rows if row["kind"] == "weapon" and row["tier"] in {"Legendary", "Exotic"}]
    recommendations = []
    for row in weapons:
        verdict, reasons = perk_eval.evaluate_weapon({"tier": row["tier"], "type": row["type"], "perks": row["perks"]})
        if verdict == "DISMANTLE" and (args.locked or not row["locked"]) and not row["crafted"]:
            recommendations.append({**row, "verdict": verdict, "reasons": reasons})
    recommendations.sort(key=lambda item: (item["type"], item["name"], item["owner"]))
    if args.json:
        print(json.dumps(recommendations, indent=2, sort_keys=True))
        return
    if not recommendations:
        print("No dismantle recommendations found.")
        return
    for row in recommendations[: args.limit] if args.limit else recommendations:
        lock = " locked" if row["locked"] else ""
        print(f"{row['type']}: {row['name']} [{row['owner']} {row['location']}]{lock}")
        if row["perks"]:
            print(f"  perks: {' | '.join(row['perks'][:8])}")
        print(f"  why: {'; '.join(row['reasons'])}")


def print_table(rows):
    if not rows:
        print("No items found.")
        return
    header = f"{'Owner':8} {'Loc':10} {'Kind':7} {'Name':32} {'Type':22} {'Pow':>4} {'L'}"
    print(header)
    print("-" * len(header))
    for row in rows:
        print(
            f"{row['owner'][:8]:8} {row['location'][:10]:10} {row['kind'][:7]:7} "
            f"{row['name'][:32]:32} {row['type'][:22]:22} {row['power']:>4} "
            f"{'*' if row['locked'] else ''}"
        )


def build_parser():
    parser = argparse.ArgumentParser(prog="destiny", description="Persistent Destiny 2 CLI for Codex")
    sub = parser.add_subparsers(dest="command", required=True)

    auth = sub.add_parser("auth")
    auth_sub = auth.add_subparsers(dest="auth_command", required=True)
    p = auth_sub.add_parser("import-legacy", help="Import ~/.config/bungie/credentials.json")
    p.set_defaults(func=cmd_import_legacy)
    p = auth_sub.add_parser("status")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_auth_status)
    p = auth_sub.add_parser("refresh")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_auth_refresh)
    p = auth_sub.add_parser("login")
    p.add_argument("--api-key")
    p.add_argument("--client-id")
    p.add_argument("--client-secret")
    p.add_argument("--redirect-uri")
    p.add_argument("--local-callback", type=int, metavar="PORT")
    p.set_defaults(func=cmd_auth_login)

    p = sub.add_parser("profile")
    p.add_argument("--raw", action="store_true")
    p.set_defaults(func=cmd_profile)

    p = sub.add_parser("inventory")
    p.add_argument("character", nargs="?", default="all", choices=["all", "hunter", "titan", "warlock"])
    p.add_argument("--location", choices=["all", "vault", "inventory", "equipped", "postmaster"], default="all")
    p.add_argument("--kind", choices=["all", "weapon", "armor", "other"], default="all")
    p.add_argument("--search")
    p.add_argument("--limit", type=int)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_inventory)

    p = sub.add_parser("craftables", help="List crafting recipes unlocked on the selected account or character")
    p.add_argument("character", nargs="?", default="all", choices=["all", "hunter", "titan", "warlock"])
    p.add_argument("--include-locked", action="store_true", help="Include visible recipes with unmet requirements")
    p.add_argument("--search")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_craftables)

    p = sub.add_parser("rolls")
    p.add_argument("character", nargs="?", default="all", choices=["all", "hunter", "titan", "warlock"])
    p.add_argument("--postmaster", action="store_true")
    p.add_argument("--vault-only", action="store_true")
    p.add_argument("--locked", action="store_true", help="Include locked bad rolls")
    p.add_argument("--limit", type=int)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_rolls)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
    except DestinyError as exc:
        eprint(f"destiny: {exc}")
        return 1
    except KeyboardInterrupt:
        eprint("destiny: interrupted")
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
