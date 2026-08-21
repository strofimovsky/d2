# Destiny Cheatsheet

```text
CURRENT ERA: forever Monument of Triumph / Update 9.7.0
OLD SEASON/YEAR ADVICE: reject unless explicitly revalidated for Monument
PREFERENCES: free-form Markdown via D2_PREFERENCES or ~/.config/d2/preferences.md
ACTIONS: structured YAML via D2_ACTIONS or ~/.config/d2/actions.yaml
```

## Health Check

```bash
destiny auth status --json
destiny auth refresh --json
dclim --check
```

## Strict Roll Inspection

```bash
# Character postmaster
python3 scripts/inspect_rolls.py hunter --location postmaster

# Unmasterworked weapons on character
python3 scripts/inspect_rolls.py hunter --location inventory --non-masterworked
python3 scripts/inspect_rolls.py hunter --location equipped --non-masterworked

# Account-wide named weapon
python3 scripts/inspect_rolls.py all --location all --search "Prosecutor"
```

## Quick Clean

1. Load preferences and fetch fresh inventory/equipment/postmaster data.
2. Inspect every `ItemReusablePlugs` (`310`) selectable option.
3. Independently analyze current mechanics, every combination, synergy, and fit.
4. Assign a provisional grade using the configured input and priorities.
5. Corroborate keepers and uncertain calls with exact-hash light.gg.
6. Reconcile disagreement through gameplay analysis, not popularity alone.
7. Report, lock, and move only at configured thresholds.
8. Verify exact IDs, locations, and lock states.

When personal preferences make unlocked recipes supersede ordinary drops, use
`destiny craftables all --json` and match exact item hashes. Preserve shaped
copies and separate same-name Adept or other revisions.

```text
5/5       -> explain all five dimensions; lock only when permitted
4/5       -> identify one miss; use the separate 4/5 lock setting
tier level -> ignored
MW stat   -> counted
compare   -> best possible selectable combo for each copy
on person -> inventory + equipped, not vault
```

## Postmaster Transfer

```text
PullFromPostmaster -> confirm character -> optional lock -> TransferItem -> verify
```

Check slot capacity first. Restore any temporary shuttle item.

## Source Order

```text
fresh Bungie profile
current Bungie manifest
official Monument/9.7.0 sandbox and activity docs
exact-hash light.gg rendered page
Monument-era D2Foundry / Data Compendium / current testing
```
