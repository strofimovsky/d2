# CLI Installation and Authorization

This is an implementation reference for agents, contributors, and manual
troubleshooting. For normal setup, the player should point an agent at the
repository and ask it to follow `AGENTS.md`; the agent should run these commands
and request only unavoidable OAuth or secure credential input.

## Components

The local workflow has two separate tools:

- `destiny`: Python CLI for Bungie OAuth, profile reads, inventory, and a basic
  heuristic evaluator.
- `dclim`: upstream Rust utility that downloads Bungie's SQLite manifest.

The strict roll inspector in `scripts/inspect_rolls.py` combines Bungie's fresh
`ItemReusablePlugs` profile component (`310`) with item definitions from the
local manifest. See `../skills/destiny-rolls/references/bungie-data.md` for the
component set, response paths, and identifier types.

## Install This Repository

```bash
cd "$D2_REPO"
./scripts/install.sh
```

Default installed locations:

```text
~/.local/share/codex-destiny-cli/destiny
~/.local/share/codex-destiny-cli/destiny.py
~/.local/share/codex-destiny-cli/perk_eval.py
~/.local/bin/destiny
~/.codex/skills/destiny-rolls/
```

On macOS, the installer also creates `/opt/homebrew/bin/destiny` when that
directory is writable. Otherwise add `~/.local/bin` to `PATH`.

The CLI uses only Python's standard library plus its bundled `perk_eval.py`.

## Install dcli and dclim

Upstream: <https://github.com/mikechambers/dcli>

```bash
git clone https://github.com/mikechambers/dcli "$HOME/src/dcli"
cd "$HOME/src/dcli/src"
cargo build --release -p dclim
./target/release/dclim
```

The manifest is stored at:

```text
~/Library/Application Support/dcli/manifest.sqlite3
```

Put the updater on `PATH`, or set a shell variable for its checkout path:

```bash
export DCLIM="$HOME/src/dcli/src/target/release/dclim"
"$DCLIM" --check
```

Run it whenever new item hashes do not resolve or the CLI reports fewer
postmaster items than the game.

## Bungie Application Prerequisites

Create a Bungie developer application at <https://www.bungie.net/en/Application>.
The reusable CLI flow needs:

- Bungie API key
- OAuth client ID
- OAuth client secret
- Confidential OAuth client configuration so refresh tokens are issued
- Registered redirect URI; this setup uses `https://localhost:8443/callback`

Access tokens are short-lived. The refresh token is the persistent credential
and can rotate after every refresh. Save every new token response immediately.
Bungie can still revoke a grant or application key, in which case one browser
authorization is unavoidable.

## Existing and Legacy Configuration

Public config:

```text
~/.config/destiny-cli/config.json
```

Secrets:

- macOS Keychain service `codex-destiny-cli`
- fallback `~/.config/destiny-cli/secrets.json`, mode `0600`

Legacy import source:

```text
~/.config/bungie/credentials.json
```

Never print tokens, API keys, authorization codes, or client secrets in logs or
documentation.

## First Authorization

If the legacy credentials are still valid:

```bash
destiny auth import-legacy
destiny auth status --json
destiny auth refresh --json
```

For a fresh browser grant:

```bash
destiny auth login --redirect-uri https://localhost:8443/callback
```

The CLI opens Bungie's authorization page. After approval, the browser may show
a localhost connection error because nothing is serving HTTPS on port 8443.
Copy the `code` value from the resulting callback URL and paste only that code
into the waiting CLI prompt.

The repository copy of the CLI reuses stored API key/client credentials and
preserves membership and character mappings during a new login. The original
July 2026 version overwrote those public fields after login; see
`TROUBLESHOOTING.md` if using the older installed copy.

## Verification

```bash
destiny auth status --json
destiny auth refresh --json
destiny inventory hunter --location postmaster --limit 10
destiny craftables all --json
python3 scripts/inspect_rolls.py hunter --location postmaster
```

On macOS, Codex's sandbox may be unable to read Keychain even when credentials
are present. Bungie network calls and Keychain-backed commands should run with a
narrow approval for the `destiny` command or strict inspector.

## Account Mapping

The CLI stores discovered membership and character mappings in
`~/.config/destiny-cli/config.json`. Do not publish those identifiers in tracked
documentation or place them in player preferences. Always prefer the current
CLI config over hard-coded values.
