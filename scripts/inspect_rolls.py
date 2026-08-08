#!/usr/bin/env python3
"""Fetch fresh Destiny weapon instances with every selectable roll option."""

import argparse
import json
import os
import re
import sqlite3
import sys


CLI_HOME = os.environ.get(
    "DESTINY_CLI_HOME",
    os.path.join(os.path.expanduser("~"), ".local", "share", "codex-destiny-cli"),
)
sys.path.insert(0, CLI_HOME)
REPO_CLI_HOME = os.path.normpath(
    os.path.join(os.path.dirname(__file__), os.pardir, "cli")
)
if os.path.isdir(REPO_CLI_HOME):
    sys.path.insert(0, REPO_CLI_HOME)

import destiny  # noqa: E402


ROLL_COMPONENT_TYPES = destiny.INVENTORY_COMPONENT_TYPES + (("ItemReusablePlugs", 310),)
COMPONENTS = ",".join(str(value) for _, value in ROLL_COMPONENT_TYPES)
ROLL_SOCKET_INDEXES = (1, 2, 3, 4)
MASTERWORK_RE = re.compile(r"^(?:Tier \d+:|Masterworked:)\s*(.+)$")


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("character", help="Hunter, Warlock, Titan, or all")
    parser.add_argument(
        "--location",
        choices=("all", "inventory", "equipped", "postmaster", "vault"),
        default="all",
    )
    parser.add_argument("--non-masterworked", action="store_true")
    parser.add_argument("--include-exotic", action="store_true")
    parser.add_argument("--search", default="")
    return parser.parse_args()


def item_sources(profile, character_ids):
    for item in profile.get("profileInventory", {}).get("data", {}).get("items", []):
        yield item, "vault", "Vault"

    inventories = profile.get("characterInventories", {}).get("data", {})
    equipment = profile.get("characterEquipment", {}).get("data", {})
    for character_id in character_ids:
        for item in equipment.get(character_id, {}).get("items", []):
            yield item, "equipped", character_id
        for item in inventories.get(character_id, {}).get("items", []):
            location = (
                "postmaster"
                if item.get("bucketHash") == destiny.POSTMASTER_BUCKET
                else "inventory"
            )
            yield item, location, character_id


def main():
    args = parse_args()
    cfg = destiny.load_config()
    labels = cfg.get("characters", {})
    if args.character.lower() == "all":
        character_ids = set(labels)
    else:
        character_ids = {
            character_id
            for character_id, label in labels.items()
            if label.lower() == args.character.lower()
        }
    if not character_ids:
        raise SystemExit("Unknown character: {}".format(args.character))

    path = "/Destiny2/{}/Profile/{}/".format(
        cfg["membership_type"], cfg["membership_id"]
    )
    profile = destiny.api_get(path, {"components": COMPONENTS}).get("Response", {})
    components = profile.get("itemComponents", {})
    active_data = components.get("sockets", {}).get("data", {})
    reusable_data = components.get("reusablePlugs", {}).get("data", {})
    if not reusable_data:
        raise SystemExit(
            "ItemReusablePlugs component (310) is absent; assessment refused."
        )

    conn = sqlite3.connect(str(destiny.manifest_path()))
    cur = conn.cursor()

    def definition(item_hash):
        return (
            destiny.lookup_definition(cur, "DestinyInventoryItemDefinition", item_hash)
            or {}
        )

    def plug_name(item_hash):
        if item_hash is None:
            return ""
        return definition(item_hash).get("displayProperties", {}).get("name", "")

    results = []
    failures = []
    for item, location, owner in item_sources(profile, character_ids):
        if args.location != "all" and location != args.location:
            continue
        state = int(item.get("state", 0))
        if args.non_masterworked and state & 4:
            continue

        item_hash = item.get("itemHash")
        item_def = definition(item_hash)
        bucket = item_def.get("inventory", {}).get("bucketTypeHash", 0)
        tier = item_def.get("inventory", {}).get("tierTypeName", "")
        if bucket not in destiny.WEAPON_BUCKETS:
            continue
        if not args.include_exotic and tier == "Exotic":
            continue

        weapon_name = item_def.get("displayProperties", {}).get("name", "Unknown")
        if args.search and args.search.lower() not in weapon_name.lower():
            continue

        instance_id = str(item.get("itemInstanceId", ""))
        active_sockets = active_data.get(instance_id, {}).get("sockets", [])
        reusable = reusable_data.get(instance_id, {}).get("plugs", {})
        random_roll = "Random Perks" in item_def.get("displaySource", "")
        monument_weapon = "releases.v970.core" in item_def.get("traitIds", [])
        columns = []
        item_failures = []
        item_warnings = []

        for socket_index in ROLL_SOCKET_INDEXES:
            active_hash = (
                active_sockets[socket_index].get("plugHash")
                if socket_index < len(active_sockets)
                else None
            )
            options = []
            for plug in reusable.get(str(socket_index), []):
                if not plug.get("canInsert", True) or not plug.get("enabled", True):
                    continue
                name = plug_name(plug.get("plugItemHash"))
                if name and name not in options:
                    options.append(name)

            if not options and active_hash:
                options = [plug_name(active_hash)]
            if random_roll and not reusable.get(str(socket_index)):
                item_failures.append(
                    "socket {} has no ItemReusablePlugs (310) entry".format(
                        socket_index
                    )
                )
            if monument_weapon and len(options) < 2:
                item_warnings.append(
                    "ItemReusablePlugs (310) confirms Monument socket {} "
                    "has only {} option(s)".format(socket_index, len(options))
                )
            columns.append(
                {
                    "socketIndex": socket_index,
                    "active": plug_name(active_hash) if active_hash else "",
                    "optionCount": len(options),
                    "options": options,
                }
            )

        masterwork = ""
        for socket in active_sockets:
            name = plug_name(socket.get("plugHash"))
            match = MASTERWORK_RE.match(name)
            if match:
                masterwork = match.group(1)
                break
        if not masterwork:
            item_failures.append("masterwork stat was not identified")

        result = {
            "name": weapon_name,
            "type": item_def.get("itemTypeDisplayName", ""),
            "itemHash": item_hash,
            "itemInstanceId": instance_id,
            "owner": labels.get(owner, owner),
            "location": location,
            "locked": bool(state & 1),
            "masterworked": bool(state & 4),
            "crafted": bool(state & 8),
            "masterworkStat": masterwork,
            "perkColumns": columns,
            "assessmentReady": not item_failures,
            "validationErrors": item_failures,
            "validationWarnings": item_warnings,
        }
        results.append(result)
        if item_failures:
            failures.append({"itemInstanceId": instance_id, "errors": item_failures})

    conn.close()
    print(json.dumps(results, indent=2, sort_keys=True))
    if failures:
        print(json.dumps({"assessmentRefused": failures}, indent=2), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
