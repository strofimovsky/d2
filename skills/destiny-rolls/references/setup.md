# Destiny CLI Setup and Authentication

Use this reference only for installation, authentication, manifest, or Bungie
API plumbing.

## Local Tools

Primary CLI:

```bash
destiny
```

Default paths:

```text
~/.local/share/codex-destiny-cli/
~/.local/bin/destiny
~/.config/destiny-cli/config.json
~/.config/destiny-cli/secrets.json
```

Secrets use macOS Keychain when available and the mode-0600 fallback otherwise.
Legacy credentials may be imported from `~/.config/bungie/credentials.json`.
Never print tokens, API keys, authorization codes, or client secrets.

## dcli Manifest

Upstream: <https://github.com/mikechambers/dcli>

```bash
git clone https://github.com/mikechambers/dcli "$HOME/src/dcli"
cd "$HOME/src/dcli/src"
cargo build --release -p dclim
install -m 755 target/release/dclim "$HOME/.local/bin/dclim"
dclim --check
```

Default macOS manifest:

```text
~/Library/Application Support/dcli/manifest.sqlite3
```

Run `dclim` when hashes/perks do not resolve, postmaster counts look wrong, or
many items disappear from CLI output.

## Persistent OAuth

Create a confidential Bungie application at
<https://www.bungie.net/en/Application> with an API key, client ID, client
secret, and registered callback such as `https://localhost:8443/callback`.

```bash
destiny auth status --json
destiny auth import-legacy
destiny auth refresh --json
destiny auth login --redirect-uri https://localhost:8443/callback
```

After browser approval, copy only the `code` query value from the callback URL
into the waiting CLI. A localhost connection error is expected when no callback
server is running. Authorization codes are single-use and state-bound.

Access tokens are short-lived. Refresh tokens persist but rotate, so save every
new token response. Browser authorization is needed again only after revocation
or expiry. The repository CLI merges new app fields into existing configuration
so membership and character mappings survive reauthorization.

## Preferences and Actions

Player preferences are free-form Markdown. The skill loads the first existing
file:

1. `$D2_PREFERENCES`
2. `~/.config/d2/preferences.md`
3. Repository `config/preferences.local.md`
4. Repository `config/preferences.example.md`
5. Legacy `~/.config/d2/preferences.yaml`

Mutation permissions are separate structured YAML, loaded from `$D2_ACTIONS`,
`~/.config/d2/actions.yaml`, repository `config/actions.local.yaml`, or the
read-only public example. Never authorize mutations from preference prose.

The installer copies local files when present and otherwise installs public
examples only when no installed equivalents exist.

## Inventory and Raw Data

Useful commands:

```bash
destiny inventory hunter --location postmaster --json
destiny inventory all --location postmaster --json
destiny inventory hunter --kind weapon --location vault --json
destiny rolls hunter --postmaster --json
```

Treat `destiny rolls` only as a first pass. Strict assessment requires the
bundled inspector and all instance-specific options from Bungie's
`ItemReusablePlugs` component (`310`). Read `bungie-data.md` for the full data
model and joins.

Needed profile components:

```text
102,200,201,205,300,304,305,310
```

Common profile endpoint:

```text
GET /Platform/Destiny2/{membershipType}/Profile/{membershipId}/?components=102,200,201,205,300,304,305,310
```

For item-component paths, plug-set caveats, and the named Lost Items Postmaster
bucket hash, read `bungie-data.md`. Refuse final assessment if required
per-instance random-roll data is absent.

Lock endpoint:

```text
POST /Platform/Destiny2/Actions/Items/SetLockState/
```
