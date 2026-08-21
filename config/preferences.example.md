# Destiny Player Preferences

Write your preferences here in ordinary language. Add, remove, or rename
sections freely. The agent should interpret the meaning rather than expect a
fixed schema.

This public example is intentionally neutral. I have not chosen a default
between PvP and PvE, and I have not specified controller or mouse and keyboard.
Ask when the current request does not make those choices clear.

## Weapon Rolls

Tell me whether you want only perfect rolls, useful near-misses, unusual build
rolls, or broad keep suggestions. Describe what "good" means to you and whether
masterwork direction, current upgrade tier, origin traits, or ease of use matter.
Also say whether unlocking a weapon's exact crafting recipe makes every
ordinary non-crafted copy automatically redundant for cleanup.

## PvP

Describe your input method, preferred modes, engagement ranges, weapon types,
and whether you value consistency, lethality, handling, range, stability, or
kill-chain potential.

## PvE

Describe the content you play and whether you favor simple uptime, maximum DPS,
total damage, add clear, survivability, ability energy, champion coverage, or
team support.

## Builds

List favorite subclasses, Exotics, abilities, loops, and any play styles you
dislike. Mention whether you prefer passive effects, aggressive melee play,
weapon-focused builds, or ability-heavy builds.

## Armor

Describe desired stats and build goals. Put any rule that permits moving or
deleting armor in `actions.local.yaml`, not here.

## Sources and Presentation

Say how much explanation you want and whether external video links are useful.
The default workflow first performs an independent sandbox, perk-synergy,
build-fit, and player-fit analysis, then uses exact-hash light.gg as an important
corroborating signal. Parse Light remains disabled unless you explicitly opt in
and configure `PARSE_API_KEY`.
