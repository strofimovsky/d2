# Customization

The customization model separates human preferences from machine-enforced
safety. A player should be able to adopt the repository by editing ordinary
Markdown, while ambiguous prose must never silently authorize inventory changes.

## Player Preferences

Player taste lives in a free-form Markdown file. Use the first existing file:

1. Path in `D2_PREFERENCES`
2. `~/.config/d2/preferences.md`
3. Repository `config/preferences.local.md`
4. Repository `config/preferences.example.md`
5. Legacy `~/.config/d2/preferences.yaml`, when no Markdown profile exists

There is no required heading or schema. Describe input method, PvP/PvE focus,
weapon priorities, grading expectations, preferred build loops, armor goals,
source preferences, and desired answer style in normal sentences. The current
request overrides preference prose for that request.

Do not put OAuth secrets, membership IDs, or character IDs in the preference
file. The Destiny CLI owns account mapping in
`~/.config/destiny-cli/config.json` and secrets in Keychain or its private
fallback file.

## Action Policy

Inventory permissions remain structured. Use the first existing file:

1. Path in `D2_ACTIONS`
2. `~/.config/d2/actions.yaml`
3. Repository `config/actions.local.yaml`
4. Repository `config/actions.example.yaml`

The action policy controls whether the agent may lock, move, delete, unlock, or
triage items; applicable grade thresholds; whether explicit confirmation is
required; and post-action verification. Never infer mutation permission from
free-form preferences.

The public example disables all mutations. When the action file is absent,
invalid, or ambiguous, use the same read-only behavior. `hard_blocks` are
maximum safety constraints, not suggestions.

## Why Two Files

- Markdown is easy for ordinary players to understand and customize.
- Natural language handles nuanced preferences better than a growing schema.
- YAML makes dangerous permissions explicit and reviewable.
- Recommendation preferences can evolve without changing scripts.
- A public checkout cannot inherit another player's account or mutation policy.

## Installation

The installer copies local files when present:

```text
config/preferences.local.md -> ~/.config/d2/preferences.md
config/actions.local.yaml   -> ~/.config/d2/actions.yaml
```

If a local file is absent, its public example is installed only when the
corresponding installed file does not already exist. A legacy
`preferences.yaml` also suppresses installation of the neutral Markdown example,
so existing preferences remain active. Installed files use mode `0600`.
Markdown takes precedence whenever both formats exist.

## General Correctness Rules

The permanent Monument boundary, fresh profile reads, complete
`ItemReusablePlugs` inspection, exact-hash validation, and post-action
verification are repository rules rather than personal preferences. The Bungie
identifier model is documented in
`../skills/destiny-rolls/references/bungie-data.md`.

## Private Notes

Everything below `private/` is ignored except its README. Build baselines,
inventory snapshots, and conversation history belong there and must never
replace a fresh Bungie profile.
