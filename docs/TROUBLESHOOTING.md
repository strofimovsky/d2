# Troubleshooting and Learned Failure Modes

## An Older Guide Looks Authoritative

The current forever sandbox is Monument of Triumph / Update 9.7.0. Previous
seasons and years often do not apply at all, even when a guide names the same
weapon or activity.

Before using older information, verify:

- Exact item hash and revision
- Current frame and RPM
- Current random perk pool
- Current perk descriptions and values
- Current artifact and armor interactions
- Current acquisition/activity reward path

If any of those cannot be verified, do not use the old guide for a current 5/5,
build, farm, or dismantle decision.

## Postmaster Looks Empty but the Game Says Full

Observed failure: Hunter showed one item in the CLI while the raw **Lost Items**
Postmaster bucket held 21.

Cause: stale local manifest could not resolve new item hashes, and the CLI
silently skipped unresolved items.

Fix:

```bash
dclim
```

Then rerun the fresh profile/inspector. Also inspect raw items in the **Lost
Items** Postmaster bucket (`DestinyInventoryBucketDefinition` hash `215593132`)
before concluding that a postmaster is empty.

Future CLI improvement: show unresolved hashes instead of dropping rows.

## Hidden Perks Were Missed

Observed failure: active socket component `305` showed only selected perks, even
though every Monument drop had two or three options.

Cause: Bungie's `ItemReusablePlugs` component (`310`) was omitted.

Fix: require `itemComponents.reusablePlugs` from `ItemReusablePlugs` (`310`),
enumerate socket indexes independently, and refuse active-only assessment. See
`../skills/destiny-rolls/references/bungie-data.md`. This invalidated several
early roll conclusions in the conversation.

## Confirmed One-Option Socket vs Missing Data

Some Monument-tagged drops legitimately expose one selectable trait. The strict
inspector initially rejected all such items.

Correct behavior:

- If `ItemReusablePlugs` (`310`) explicitly contains an entry with one option,
  assess it and emit a warning.
- If the reusable-plug entry is absent, fail closed.

## Masterwork Socket Assumptions

Weapon generations and crafted items place intrinsic/masterwork information in
different sockets. A fixed masterwork index produced errors.

Fix: scan resolved active plugs for `Tier N: STAT` or `Masterworked: STAT` and
extract the stat name dynamically. Crafted weapons may still require separate
handling rather than random-roll grading.

## Null or Empty Active Socket

One vault item had an empty active socket, causing an attempted lookup of a null
hash. Inspectors must tolerate an absent active plug while still requiring valid
reusable options for random-roll columns.

## Keychain Appears Empty in Codex

Sandboxed commands may report no access/client/refresh token even when macOS
Keychain contains them. The same command outside the sandbox sees the secrets.

Run Bungie network and Keychain-backed operations with a narrow approved command
prefix. Do not copy secrets into shell arguments or transcripts.

## OAuth Refresh Returns `ApplicationTokenKeyIdDoesNotExist`

The saved Bungie grant or application key was revoked. Importing an old legacy
refresh token does not repair it.

Fix: perform a new browser authorization with the existing confidential app:

```bash
destiny auth login --redirect-uri https://localhost:8443/callback
```

Then verify rotation:

```bash
destiny auth refresh --json
```

## Login Removes Character Mapping

The original CLI called `save_config({api_key, client_id})` after login, replacing
membership ID and character labels. Authentication succeeded, but inventory
commands then failed with `Unknown character: all`.

The repository copy fixes this by merging the new app fields into the existing
public config. If using the older installed CLI, restore only non-secret fields
from the legacy file after login; do not re-import its stale refresh token.

## Local Callback Port Mismatch

The Bungie app is registered for `https://localhost:8443/callback`. A helper that
starts plain HTTP on a different temporary port cannot capture that redirect.

Reliable flow: use the registered redirect, copy the code from the resulting URL,
and paste the code into the waiting CLI. Never reuse a code; OAuth authorization
codes are single-use and state-bound.

## Locking While an Item Is in Postmaster

Bungie accepted lock calls but the state did not persist on postmaster items.

Reliable flow:

1. Pull from postmaster.
2. Confirm item on character.
3. Lock exact instance.
4. Transfer to vault.
5. Verify.

## Direct Postmaster-to-Vault Transfer Fails

`TransferItem` cannot directly address a postmaster item and may return item not
found. Use `PullFromPostmaster`, then `TransferItem`.

## `DestinyNoRoomInDestination`

The character's matching weapon slot is full. Temporarily vault one unlocked,
unequipped weapon in that slot, pull and vault the postmaster item, then restore
the shuttle. Verify the full set afterward.

## HTTP Success but State Did Not Change

Bungie mutation endpoints can return a successful HTTP request while the actual
operation result or a later profile does not match expectations.

- Parse Bungie's `ErrorStatus` and response body.
- Use numeric 64-bit IDs.
- Space requests.
- Avoid mixing cached/enriched and raw profile snapshots.
- Verify every target from one fresh raw profile after a cache delay.

## Profile Cache Makes Moved Items Look Stale

After a move, an immediate enriched inventory read sometimes showed the old
container while one raw profile response showed the correct vault state. Locate
the exact instance ID across every container in one response before retrying an
action that may already have succeeded.

## Full Vault Output Is Unmanageable

A vault may contain hundreds of weapons; raw tool output truncates and crafted
items complicate strict grading.

Use exact filters, generate machine-readable local reports, separate crafted
manual-review entries, and validate only the narrowed candidate set against
light.gg. Do not use a shallow universal perk heuristic as the final answer.
