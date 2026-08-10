# Weapon, Build, and Inventory Sources

## Temporal Boundary

The permanent current era is **Monument of Triumph / Update 9.7.0**, launched
June 9, 2026. Previous seasons and years are not presumed compatible. In many
cases they are actively misleading because the final update changed perk pools,
weapon revisions, frames, artifacts, armor, reward tiers, activities, and
acquisition routes.

Source acceptance rule:

1. Prefer official/current material and sources updated for Monument.
2. Require the exact Bungie item hash for weapon advice.
3. Treat pre-Monument articles and videos as historical leads only.
4. Revalidate every old mechanical claim before including it in a recommendation.
5. If current evidence is unavailable, say so instead of substituting old advice.

## Authority Order

This order describes which source proves each kind of fact; it is not permission
to delegate judgment to the first site with a roll label. Roll recommendations
start with an independent mechanics, synergy, build-fit, and player-fit analysis.
External recommendation data then tests that conclusion.

### 1. Fresh Bungie Profile

Use for:

- Current ownership and location
- Exact item instance IDs
- Lock/crafted/masterworked state
- Active sockets
- Instance-specific hidden/selectable perks through Bungie's
  `ItemReusablePlugs` component (`310`)

API documentation: <https://bungie-net.github.io/>

Manifest operation:
<https://bungie-net.github.io/multi/operation_get_Destiny2-GetDestinyManifest.html>

### 2. Bungie Manifest

Use for:

- Item names, frames, damage type, rarity, and definitions
- Plug/perk names and descriptions
- Possible perk pools and socket definitions
- Exact item version/hash validation

The downloadable manifest is the correct local database for ordinary light.gg
weapon/perk information. Update it with `dclim`.

### 3. Official Bungie Patch and Activity Documentation

Use for current sandbox values, rewards, activity availability, armor/tier rules,
and acquisition changes.

- Monument support guide:
  <https://help.bungie.net/hc/en-us/articles/49848696022548-Destiny-2-Monument-of-Triumph-and-Update-9-7-0-Support-Guide>
- Update 9.7.0:
  <https://www.bungie.net/7/en-us/News/Article/destiny_update_9_7_0>
- Monument overview:
  <https://www.bungie.net/7/en-us/News/Article/monument_of_triumph_is_live>

### 4. light.gg

Use the exact hash URL:

```text
https://www.light.gg/db/items/ITEM_HASH/
```

Use for:

- Theorycrafter PvP/PvE picks
- Popular trait combinations and percentages
- Popular individual perks and masterworks
- Sample size and version context

This is an important independent signal, not a last-resort lookup. Consult it
after forming a provisional grade so it can corroborate the analysis or reveal a
combination worth reconsidering without anchoring the initial reasoning. When it
disagrees, revisit current mechanics and build fit. Change the verdict only for
the gameplay reason uncovered by that review, not because a perk is more popular.

Direct automation often returns HTTP 402, while the same public page works in a
normal rendered Chrome session without light.gg sign-in. Browser inspection is
the established fallback.

light.gg popularity methodology:
<https://www.light.gg/god-roll/popular/trait-combos/faq/>

There is no known maintained official bulk download of light.gg's derived
popularity/god-roll database. Do not scrape aggressively.

The independent [Parse Light API](https://parse.bot/marketplace/22835138-718b-4848-8baf-4c93c42f6c18/light-gg-api)
is an optional structured wrapper over public light.gg and Bungie data. As of
August 2026 it exposes weapon lookup, details, popularity, and perk search. It
requires a Parse API key and charges credits per successful call; weapon details
cost substantially more than search. Its popular trait combinations are not
separated into PvP and PvE.

Use Parse Light only when the active preference prose explicitly opts in and
`PARSE_API_KEY` exists. It may accelerate structured collection of popularity
and review data, but it is not official, not a bulk database, and not the
default source. Verify exact hash and freshness, and retain rendered light.gg
plus current sandbox evidence for final mode-specific grading.

### 5. D2Foundry and Data Compendium

- D2Foundry: <https://d2foundry.gg/>
- Destiny spreadsheet directory: <https://linktr.ee/destinyspreadsheets>

Use these for stat modeling, perk behavior, damage values, ranges, and community
testing. Verify patch date and exact weapon version.

### 6. DIM and Wishlists

- DIM: <https://app.destinyitemmanager.com/>
- DIM home/docs: <https://destinyitemmanager.com/>
- Sliflist: <https://www.sliflist.com/>

DIM wishlist format is the better bulk roll-exchange mechanism:

```text
dimwishlist:item=ITEM_HASH&perks=PERK_HASH,PERK_HASH
```

D2Foundry can export selected rolls in DIM wishlist format. Wishlists are useful
for repeatable hash matching, but must still be adapted for the active profile's
input method, priorities, and current sandbox changes.

DIM item tags are stored by DIM Sync, not Bungie's inventory API. Use DIM browser
automation for tags; use Bungie locking for cross-client item protection.

### 7. Endgame and Community Analysis

Current Aegis endgame analysis, CrucibleGuidebook, current YouTube build guides,
and focused community testing are useful secondary sources. Prefer recent posts
with explicit test conditions over generic SEO tier lists. "Recent" here means
Monument-era, not merely recent within an earlier expansion year.

## Source Rules

- Bungie profile/manifest proves what the item is and what it can select.
- Official docs prove current system rules.
- Independent analysis establishes role, perk synergy, build fit, and player fit.
- light.gg is an important corroborating and disagreement signal for desirability.
- Popularity never proves a strict 5/5.
- Any current-meta statement should carry an as-of date and be rechecked later.
