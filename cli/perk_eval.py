"""
Weapon-type-aware perk evaluation for Destiny 2.
Good perk combos are specific to weapon type, not universal.
"""

WEAPON_PERK_MAP = {
    "Hand Cannon": {
        "good_pve": {
            "Explosive Payload", "Frenzy", "Rapid Hit", "Voltshot", "Incandescent",
            "Subsistence", "Golden Tricorn", "Fourth Time's the Charm", "Vorpal Weapon",
            "Pugilist", "Demolitionist", "Heal Clip", "Keep Away", "Air Trigger",
            "Precision Instrument", "Headstone", "One For All",
        },
        "good_pvp": {
            "Opening Shot", "Explosive Payload", "Eye of the Storm", "Moving Target",
            "Precision Instrument", "Perpetual Motion", "Keep Away", "Kill Clip",
            "Rangefinder", "Quickdraw", "Snapshot Sights",
        },
        "bad": {"Hip-Fire Grip", "Grave Robber", "Thresh", "Underdog"},
    },
    "Pulse Rifle": {
        "good_pve": {
            "Demolitionist", "Incandescent", "Voltshot", "Repulsor Brace",
            "Destabilizing Rounds", "Perpetual Motion", "Frenzy", "Kill Clip",
            "Stats for All", "One For All", "Rewind Rounds", "Chain Reaction",
            "Envious Arsenal", "Chaos Reshaped", "Kinetic Tremors", "Desperate Measures",
            "Headstone", "Feeding Frenzy",
        },
        "good_pvp": {
            "Keep Away", "Kill Clip", "Lone Wolf", "Headseeker", "Perpetual Motion",
            "Zen Moment", "Heating Up", "Eye of the Storm", "Moving Target",
            "Rapid Hit", "Desperado", "Closing Time",
        },
        "bad": {"Hip-Fire Grip", "Grave Robber", "Ambitious Assassin", "Slideshot", "Unrelenting"},
    },
    "Submachine Gun": {
        "good_pve": {
            "Feeding Frenzy", "Kill Clip", "Voltshot", "Subsistence", "Onslaught",
            "Threat Detector", "Surrounded", "Frenzy", "Demolitionist", "Adrenaline Junkie",
            "Golden Tricorn", "Repulsor Brace", "Destabilizing Rounds", "Headstone",
            "Desperado", "Incandescent", "Hatchling",
        },
        "good_pvp": {
            "Perpetual Motion", "Kill Clip", "Rangefinder", "Target Lock",
            "Dynamic Sway Reduction", "Tap the Trigger", "Moving Target",
            "Threat Detector", "Swashbuckler",
        },
        "bad": {"Triple Tap", "Fourth Time's the Charm", "Box Breathing", "Firing Line", "Opening Shot", "Hip-Fire Grip"},
    },
    "Auto Rifle": {
        "good_pve": {
            "Stats for All", "Incandescent", "Subsistence", "Onslaught",
            "Fourth Time's the Charm", "Target Lock", "Feeding Frenzy", "Rampage",
            "Demolitionist", "Kinetic Tremors", "Headstone", "Destabilizing Rounds",
            "Repulsor Brace", "Eddy Current", "Jolting Feedback", "Frenzy",
        },
        "good_pvp": {
            "Dynamic Sway Reduction", "Tap the Trigger", "Rampage", "Perpetual Motion",
            "Kill Clip", "Keep Away", "Target Lock", "Zen Moment", "To the Pain",
            "Closing Time",
        },
        "bad": {"Opening Shot", "Snapshot Sights", "Firmly Planted", "Box Breathing", "Shoot to Loot"},
    },
    "Scout Rifle": {
        "good_pve": {
            "Rapid Hit", "Explosive Payload", "Fourth Time's the Charm", "Frenzy",
            "Vorpal Weapon", "Demolitionist", "Incandescent", "Subsistence",
            "Firefly", "Dragonfly", "Stats for All", "One For All", "Shoot to Loot",
            "Triple Tap", "Firing Line", "Headstone",
        },
        "good_pvp": {
            "Rapid Hit", "Explosive Payload", "Keep Away", "Kill Clip", "Moving Target",
            "Perpetual Motion", "Precision Instrument", "No Distractions", "Opening Shot",
        },
        "bad": {"Surrounded", "Grave Robber", "Threat Detector", "Hip-Fire Grip"},
    },
    "Shotgun": {
        "good_pve": {
            "Grave Robber", "One-Two Punch", "Trench Barrel", "Threat Detector",
            "Lead from Gold", "Recombination", "Overflow", "Cascade Point",
            "Subsistence", "Field Prep", "Repulsor Brace", "Destabilizing Rounds",
            "Auto-Loading Holster", "Vorpal Weapon", "Surrounded",
        },
        "good_pvp": {
            "Slideshot", "Opening Shot", "Threat Detector", "Perpetual Motion",
            "Offhand Strike", "Vorpal Weapon", "Elemental Capacitor", "Quickdraw",
            "Snapshot Sights",
        },
        "bad": {"Triple Tap", "Rangefinder", "Ambitious Assassin", "Thresh", "Outlaw"},
    },
    "Sniper Rifle": {
        "good_pve": {
            "Triple Tap", "Firing Line", "Fourth Time's the Charm", "Bait and Switch",
            "Rewind Rounds", "Reconstruction", "Recombination", "Envious Arsenal",
            "Vorpal Weapon", "Lead from Gold", "Envious Assassin", "Elemental Honing",
        },
        "good_pvp": {
            "Snapshot Sights", "Opening Shot", "Closing Time", "Lone Wolf",
            "Moving Target", "Quickdraw", "No Distractions", "Firmly Planted",
            "Discord", "Built to Last",
        },
        "bad": {"Hip-Fire Grip", "Subsistence", "Rampage", "Kill Clip", "Grave Robber", "Surrounded"},
    },
    "Fusion Rifle": {
        "good_pve": {
            "Auto-Loading Holster", "Controlled Burst", "Reconstruction", "Lead from Gold",
            "Chill Clip", "Demolitionist", "Incandescent", "Rewind Rounds",
            "Reservoir Burst", "Vorpal Weapon",
        },
        "good_pvp": {
            "Under Pressure", "Closing Time", "Successful Warm-Up", "Firmly Planted",
            "Perpetual Motion", "Kickstart", "Heating Up", "Rangefinder",
            "Lone Wolf",
        },
        "bad": {"Triple Tap", "Outlaw", "Hip-Fire Grip", "Opening Shot", "Ambitious Assassin"},
    },
    "Trace Rifle": {
        "good_pve": {
            "Rewind Rounds", "Incandescent", "Stats for All", "Voltshot",
            "Subsistence", "Killing Tally", "Hatchling", "Overflow",
            "Reconstruction", "Frenzy", "One For All", "Target Lock",
            "Trickle Charge",
        },
        "good_pvp": {
            "Dynamic Sway Reduction", "Tap the Trigger", "Hip-Fire Grip", "Voltshot",
            "Perpetual Motion", "Golden Tricorn", "Slice",
        },
        "bad": {"Opening Shot", "Snapshot Sights", "Triple Tap", "Explosive Payload"},
    },
    "Rocket Launcher": {
        "good_pve": {
            "Envious Arsenal", "Bait and Switch", "Reconstruction", "Envious Assassin",
            "Field Prep", "Explosive Light", "Auto-Loading Holster", "Impulse Amplifier",
            "Bipod", "Tracking Module", "Cluster Bomb", "Chain Reaction",
        },
        "good_pvp": {
            "Tracking Module", "Cluster Bomb", "Lone Wolf", "Explosive Light",
            "Impulse Amplifier", "Danger Zone", "Auto-Loading Holster", "Vorpal Weapon",
        },
        "bad": {"Triple Tap", "Fourth Time's the Charm", "Subsistence", "Kill Clip", "Outlaw", "Rampage"},
    },
    "Sword": {
        "good_pve": {
            "Relentless Strikes", "Whirlwind Blade", "Surrounded", "Eager Edge",
            "Tireless Blade", "Chain Reaction", "Bait and Switch", "Frenzy",
            "Flash Counter",
        },
        "good_pvp": {
            "Eager Edge", "Vorpal Weapon", "Cold Steel", "Valiant Charge",
            "Assassin's Blade",
        },
        "bad": {"Firing Line", "Opening Shot", "Snapshot Sights", "Rangefinder", "Thresh"},
    },
    "Combat Bow": {
        "good_pve": {
            "Archer's Tempo", "Explosive Head", "Rapid Hit", "Kill Clip",
            "Incandescent", "Precision Instrument", "Dragonfly", "Voltshot",
            "Repulsor Brace", "Destabilizing Rounds", "Impulse Amplifier",
            "Swashbuckler", "Headstone",
        },
        "good_pvp": {
            "Archer's Tempo", "Moving Target", "Successful Warm-Up", "Sword Logic",
            "Killing Wind", "Kill Clip", "Swashbuckler", "Impulse Amplifier",
            "Disruption Break", "Precision Instrument", "Hip-Fire Grip",
            "Butterfly",
        },
        "bad": {"Subsistence", "Feeding Frenzy", "Auto-Loading Holster", "Rampage",
                "Fourth Time's the Charm", "Ambitious Assassin"},
    },
    "Sidearm": {
        "good_pve": {
            "Feeding Frenzy", "Incandescent", "Destabilizing Rounds", "Repulsor Brace",
            "Heal Clip", "Surrounded", "Subsistence", "Frenzy", "Lead from Gold",
            "One For All", "Headstone", "Rimestealer", "Demolitionist",
            "Pugilist", "Swashbuckler", "Voltshot",
        },
        "good_pvp": {
            "Moving Target", "Kill Clip", "Tap the Trigger", "Rangefinder",
            "Perpetual Motion", "Precision Instrument", "Zen Moment", "Headseeker",
            "Feeding Frenzy", "Cooling Baubles",
        },
        "bad": {"Triple Tap", "Fourth Time's the Charm", "Firing Line", "Box Breathing",
                "Field Prep", "Opening Shot"},
    },
    "Linear Fusion Rifle": {
        "good_pve": {
            "Fourth Time's the Charm", "Bait and Switch", "Triple Tap", "Firing Line",
            "Rewind Rounds", "Clown Cartridge", "Envious Assassin", "Surrounded",
            "Precision Instrument", "Reconstruction", "Overflow", "Reservoir Burst",
            "Frenzy",
        },
        "good_pvp": {
            "Keep Away", "High-Impact Reserves", "Rapid Hit", "Vorpal Weapon",
            "No Distractions", "Box Breathing", "Snapshot Sights", "Moving Target",
            "Heating Up", "Rampage", "Discord", "Opening Shot",
        },
        "bad": {"Hip-Fire Grip", "Subsistence", "Kill Clip", "Grave Robber"},
    },
    "Machine Gun": {
        "good_pve": {
            "Reconstruction", "Killing Tally", "Fourth Time's the Charm", "Target Lock",
            "Feeding Frenzy", "Incandescent", "Subsistence", "Rewind Rounds",
            "Demolitionist", "Frenzy", "Hatchling", "Overflow", "Jolting Feedback",
            "Destabilizing Rounds", "Repulsor Brace", "Onslaught",
        },
        "good_pvp": {
            "Dynamic Sway Reduction", "Tap the Trigger", "Killing Tally", "Subsistence",
            "Sword Logic", "Zen Moment", "Target Lock", "Under Pressure", "Rangefinder",
        },
        "bad": {"Opening Shot", "Snapshot Sights", "Firmly Planted", "Chill Clip"},
    },
    "Grenade Launcher": {
        "good_pve": {
            "Spike Grenades", "Full Court", "Field Prep", "Chain Reaction",
            "Auto-Loading Holster", "Envious Assassin", "Bait and Switch",
            "Demolitionist", "Ambitious Assassin", "Threat Detector", "Voltshot",
            "Lead from Gold", "One For All",
        },
        "good_pvp": {
            "Proximity Grenades", "Chain Reaction", "Auto-Loading Holster",
            "Disruption Break", "Quickdraw", "Vorpal Weapon", "Impulse Amplifier",
            "Danger Zone",
        },
        "bad": {"Triple Tap", "Outlaw", "Rangefinder", "Kill Clip", "Hip-Fire Grip"},
    },
    "Glaive": {
        "good_pve": {
            "Impulse Amplifier", "Unstoppable Force", "Grave Robber", "Swashbuckler",
            "Close to Melee", "Demolitionist", "Chill Clip", "Threat Detector",
            "Frenzy", "Subsistence", "Surrounded", "Vorpal Weapon",
        },
        "good_pvp": {
            "Impulse Amplifier", "Swashbuckler", "Threat Detector", "Vorpal Weapon",
            "Perpetual Motion", "Close to Melee", "Grave Robber", "Kill Clip",
        },
        "bad": {"Firing Line", "Triple Tap", "Box Breathing", "Outlaw", "Fourth Time's the Charm"},
    },
}


def get_weapon_type_key(item_type_display):
    """Map itemTypeDisplayName to our perk map key."""
    t = item_type_display.lower()
    for key in WEAPON_PERK_MAP:
        if key.lower() in t:
            return key
    if "bow" in t:
        return "Combat Bow"
    if "smg" in t or "submachine" in t:
        return "Submachine Gun"
    if "linear" in t:
        return "Linear Fusion Rifle"
    if "fusion" in t:
        return "Fusion Rifle"
    if "grenade" in t:
        return "Grenade Launcher"
    return None


def evaluate_weapon(weapon_entry):
    """
    Evaluate a weapon based on its type-specific perk quality.
    Returns (verdict, reasons) where verdict is "KEEP" or "DISMANTLE".
    """
    if weapon_entry["tier"] == "Exotic":
        return "KEEP", ["Exotic"]

    wtype = get_weapon_type_key(weapon_entry["type"])
    if not wtype:
        return "KEEP", ["unknown weapon type"]

    perk_map = WEAPON_PERK_MAP[wtype]
    perks = set(weapon_entry["perks"])

    good_pve = perks & perk_map["good_pve"]
    good_pvp = perks & perk_map["good_pvp"]
    bad = perks & perk_map["bad"]
    all_good = good_pve | good_pvp

    reasons = []

    if not all_good:
        if bad:
            return "DISMANTLE", [f"bad perks for {wtype}: {', '.join(sorted(bad))}; no good perks"]
        else:
            return "DISMANTLE", [f"no standout perks for {wtype}"]

    if good_pve:
        reasons.append(f"PvE: {', '.join(sorted(list(good_pve)[:3]))}")
    if good_pvp:
        reasons.append(f"PvP: {', '.join(sorted(list(good_pvp)[:3]))}")

    return "KEEP", reasons
