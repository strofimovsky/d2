# Bungie Profile Data Reference

Use this reference when reading raw `GetProfile` responses, debugging incomplete
inventory output, or explaining the numeric constants used by the roll inspector.

## Three Kinds of Identifier

- **Component type**: an enum value in the `components=` query parameter that
  selects a section of live API data. Example: `ItemReusablePlugs` is `310`.
- **Definition hash**: an unsigned 32-bit identifier resolved through a specific
  manifest table. A hash is unique only within its definition type. Example:
  `215593132` resolves through `DestinyInventoryBucketDefinition` to `Lost Items`.
- **Item instance ID**: a 64-bit identifier for one owned copy. Bungie serializes
  it as a JSON string and uses it as a key in item-component dictionaries. Do
  not store it in a JavaScript `Number`.

Never present a bare component number or hash in user-facing documentation.
Name its enum or manifest definition first, then include the raw value when it
helps with API calls or debugging.

## Components Requested by the Inspector

The inspector requests:

```text
102,200,201,205,300,304,305,310
```

These are `DestinyComponentType` values:

| Value | Enum name | Why it is requested |
| ---: | --- | --- |
| 102 | `ProfileInventories` | Profile-level inventory, including vault buckets |
| 200 | `Characters` | Character IDs and summary data |
| 201 | `CharacterInventories` | Carried items and character-scoped Lost Items |
| 205 | `CharacterEquipment` | Equipped items |
| 300 | `ItemInstances` | Per-instance state such as damage and gear data |
| 304 | `ItemStats` | Calculated stats for owned instances |
| 305 | `ItemSockets` | Current socket state and active `plugHash` values |
| 310 | `ItemReusablePlugs` | Per-instance reusable/selectable plug state |

The API accepts numeric or enum names in the query. This project uses numbers
because they are compact and work consistently with the local CLI.

## ItemReusablePlugs Component 310

`ItemReusablePlugs` is Bungie's name for component type `310`. Bungie split it
from `ItemSockets` (`305`) because reusable-plug responses can be very large.

For an owned random-roll weapon:

- `ItemSockets` shows what is selected now.
- `ItemReusablePlugs` shows per-instance reusable options and insertion state.
- The manifest resolves plug hashes to names and describes the weapon's possible
  pool, but does not identify which options this particular copy received.
- light.gg helps judge desirability; it does not prove ownership or selectability.

The important response paths are:

```text
Response.itemComponents.sockets.data[ITEM_INSTANCE_ID].sockets[SOCKET_INDEX].plugHash
Response.itemComponents.reusablePlugs.data[ITEM_INSTANCE_ID].plugs[SOCKET_INDEX][]
Response.itemComponents.reusablePlugs.data[ITEM_INSTANCE_ID].plugs[SOCKET_INDEX][].plugItemHash
```

`ITEM_INSTANCE_ID` and the dictionary form of `SOCKET_INDEX` are JSON object
keys, so they appear as strings. `plugHash` and `plugItemHash` are
`DestinyInventoryItemDefinition` hashes.

Simplified shape:

```json
{
  "itemComponents": {
    "sockets": {
      "data": {
        "ITEM_INSTANCE_ID": {
          "sockets": [
            {},
            {"plugHash": 111},
            {"plugHash": 222}
          ]
        }
      }
    },
    "reusablePlugs": {
      "data": {
        "ITEM_INSTANCE_ID": {
          "plugs": {
            "1": [
              {"plugItemHash": 111, "canInsert": true, "enabled": true},
              {"plugItemHash": 333, "canInsert": true, "enabled": true}
            ]
          }
        }
      }
    }
  }
}
```

The inspector joins inventory rows and component rows by `itemInstanceId`, then
resolves the owned weapon's `itemHash` and every `plugItemHash` through the
current `DestinyInventoryItemDefinition` manifest table.

### Scope of the Completeness Rule

Bungie's socket model can draw valid plugs from several sources. The manifest's
`plugSources` bitmask can point to per-item reusable plugs, static definition
entries, profile plug sets, character plug sets, or inventory-owned plugs. A
general socket editor must merge every indicated source.

This project's stricter rule is narrower: an owned random-roll weapon cannot be
graded when a core random-roll column lacks per-instance reusable-plug data,
because the tool cannot prove which alternatives that exact copy received. A
missing `ItemReusablePlugs` entry can be legitimate for other socket types; here it
causes `assessmentReady: false` rather than a guessed keep/shred decision.

A one-option entry is different from a missing entry:

- Explicit entry with one enabled option: complete, with one choice.
- No entry for a required random-roll column: incomplete for this workflow.

## Craftables Component 1300

`Craftables` is Bungie's component type `1300`. It is returned under
`Response.characterCraftables.data[CHARACTER_ID].craftables`, keyed by a
crafting-recipe `DestinyInventoryItemDefinition` hash.

For each recipe state:

- `visible: true` means the recipe is visible to that character.
- An empty `failedRequirementIndexes` array means its crafting requirements are
  met.
- A recipe is usable account-wide for cleanup purposes when at least one
  character reports it visible with no failed requirements.

Use this live component to prove that the player can craft a weapon. Resolve the
recipe definition's `crafting.outputItemHash` to obtain the exact weapon hash
that the recipe creates, then join that output hash to owned inventory. The
manifest can describe a weapon as craftable, but it cannot prove that this
account has unlocked the pattern. Same-name revisions are not interchangeable.

## Lost Items Postmaster Bucket

The Postmaster is represented as a character inventory bucket whose manifest
definition is named **Lost Items**. Its
`DestinyInventoryBucketDefinition` hash is `215593132`.

Raw `CharacterInventories` data is a flat item list. Each
`DestinyItemComponent.bucketHash` identifies the bucket currently holding that
item. Therefore this test means "the item is currently in the Postmaster":

```python
POSTMASTER_BUCKET = 215593132  # DestinyInventoryBucketDefinition: Lost Items
is_postmaster = item["bucketHash"] == POSTMASTER_BUCKET
```

Do not confuse an owned instance's current `bucketHash` with the weapon
definition's `inventory.bucketTypeHash`, which describes its normal/default
weapon slot. Resolve bucket hashes through `DestinyInventoryBucketDefinition`
instead of relying on an unexplained literal.

When a friendly inventory table appears incomplete:

1. Pull a fresh `GetProfile` response with `CharacterInventories` (`201`).
2. Filter the named character's raw items where `bucketHash` is the Lost Items
   bucket hash.
3. Compare that raw count with the game.
4. If raw rows exist but names are unresolved, update the local manifest with
   `dclim` and rerun the inspector.

### Other Bucket Hashes Used by the CLI

These are also `DestinyInventoryBucketDefinition` hashes, resolved from the
manifest rather than arbitrary application IDs:

| Hash | Definition name |
| ---: | --- |
| 1498876634 | Kinetic Weapons |
| 2465295065 | Energy Weapons |
| 953998645 | Power Weapons |
| 3448274439 | Helmet |
| 3551918588 | Gauntlets |
| 14239492 | Chest Armor |
| 20886954 | Leg Armor |
| 1585787867 | Class Armor |

## Official Schema Links

- `DestinyComponentType`:
  <https://bungie-net.github.io/multi/schema_Destiny-DestinyComponentType.html>
- `DestinyItemReusablePlugsComponent`:
  <https://bungie-net.github.io/multi/schema_Destiny-Components-Items-DestinyItemReusablePlugsComponent.html>
- `SocketPlugSources`:
  <https://bungie-net.github.io/multi/schema_Destiny-SocketPlugSources.html>
- `DestinyItemComponent`:
  <https://bungie-net.github.io/multi/schema_Destiny-Entities-Items-DestinyItemComponent.html>
- `DestinyInventoryBucketDefinition`:
  <https://bungie-net.github.io/multi/schema_Destiny-Definitions-DestinyInventoryBucketDefinition.html>
