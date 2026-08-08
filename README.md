# Destiny 2 Local Toolkit and Knowledge Base

This repository preserves a reusable Destiny 2 workflow: persistent Bungie
authentication, local manifest lookup, complete weapon-roll inspection, strict
PvP/PvE grading, and safe inventory cleanup routines.

Personal preferences, account identifiers, build notes, and inventory history
live in ignored local files. The tracked repository is suitable for sharing.

## Current Era

The active and permanent sandbox is **Monument of Triumph, Update 9.7.0**. Treat
advice from previous seasons, episodes, expansions, or years as inapplicable by
default. Older information may describe a different weapon hash, perk pool,
frame, acquisition path, artifact, armor system, or balance state. Use it only
after proving that the exact claim still applies in Monument of Triumph.

## Set Up With Your Agent

Open this repository in a coding agent and give it this request:

> Read `AGENTS.md` and set up this Destiny 2 toolkit for me. Install the CLI,
> manifest updater, local skill, player preferences, and safe action policy.
> Ask me only for gameplay choices, action permissions, and unavoidable Bungie
> authorization steps. Keep credentials private, then verify authentication,
> manifest freshness, complete perk inspection, and a read-only inventory pull.

The agent should execute the setup commands, create ignored local configuration,
and explain any approval it needs. The player should not need to copy shell
commands from this README. For complete visibility, see
[If You Want to Know What's Happening](#if-you-want-to-know-whats-happening).

Some human interaction is unavoidable: creating or selecting a Bungie developer
application, approving OAuth in the browser, entering secrets directly into a
secure prompt, and describing personal play preferences. The agent should guide
those moments one at a time and handle the rest.

## After Setup

Continue in natural language, for example:

- "Assess every weapon in my Hunter postmaster for PvP and PvE."
- "Compare all of my Service Revolvers using every selectable perk."
- "Move only the permitted 5/5 keeps to the vault."
- "Update my preferences: I play controller and value forgiveness."
- "Check whether my manifest or Bungie authentication needs attention."

The agent uses the strict inspector because ordinary inventory output contains
only active perks. Monument-era drops can have multiple selectable options in
every random-roll column.

## Manual Reference

The implementation commands remain documented for agents, contributors, and
manual troubleshooting in `docs/CLI_SETUP.md`, `docs/ROUTINES.md`, and
`docs/CHEATSHEET.md`. They are not required reading for normal use.

## Public and Local Data

Tracked, reusable material:

- `cli/`: installable persistent Destiny CLI.
- `scripts/inspect_rolls.py`: fresh profile/`ItemReusablePlugs` roll inspector.
- `skills/destiny-rolls/`: reusable Codex skill.
- `skills/destiny-rolls/references/bungie-data.md`: component, hash, bucket, and
  raw-response reference.
- `config/preferences.example.md`: free-form player preference template.
- `config/actions.example.yaml`: structured, non-destructive action defaults.
- `docs/ROLL_ASSESSMENT.md`: strict PvP/PvE assessment method.
- `docs/ROUTINES.md`: cleanup, lock, transfer, and armor routines.
- `docs/SOURCES.md`: source hierarchy and useful URLs.
- `docs/META_SNAPSHOT.md`: dated, non-authoritative general findings.

Ignored local material:

- `config/preferences.local.md`: natural-language player preferences.
- `config/actions.local.yaml`: lock, movement, deletion, and armor permissions.
- `private/`: build notes, inventory snapshots, and session history.
- Bungie credentials under `~/.config/destiny-cli/`.

## Freshness Rule

Inventory, perk popularity, activity rewards, and meta rankings are snapshots.
Always pull Bungie data again and verify current sources before acting. Never
infer current inventory from this repository. Do not fill gaps with pre-Monument
guides merely because they discuss a same-name weapon or familiar activity.

## If You Want to Know What's Happening

Nothing in the setup needs to be opaque. Tell your agent:

> Before changing anything, show me the setup plan, every command you intend to
> run, every file you intend to create or modify, and every permission you need.
> Pause for my approval at each external or inventory-changing step.

The implementation is documented here:

- [AGENTS.md](AGENTS.md): agent behavior, safety boundaries, and setup
  responsibilities.
- [CLI setup](docs/CLI_SETUP.md): exact installation, OAuth, storage, and
  verification steps.
- [Customization](docs/CUSTOMIZATION.md): preference and action-policy loading
  and precedence.
- [Routines](docs/ROUTINES.md): lock, transfer, postmaster, and armor workflows.
- [Roll assessment](docs/ROLL_ASSESSMENT.md): how complete 5/5 grading works.
- [Bungie data](skills/destiny-rolls/references/bungie-data.md): components,
  response joins, named hashes, and the Postmaster bucket.
- [Troubleshooting](docs/TROUBLESHOOTING.md): known failures and their fixes.

Local player files are `config/preferences.local.md` and
`config/actions.local.yaml`. Authentication config lives under
`~/.config/destiny-cli/`; secrets use macOS Keychain when available or a private
mode-`0600` fallback file. The agent should show command output and final
verification results whenever asked, without exposing secrets.
