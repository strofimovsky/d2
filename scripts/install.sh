#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd -P "$(dirname "${BASH_SOURCE[0]}")/.." >/dev/null 2>&1 && pwd)"
CLI_HOME="${DESTINY_CLI_HOME:-$HOME/.local/share/codex-destiny-cli}"
BIN_HOME="${HOME}/.local/bin"
SKILL_HOME="${CODEX_HOME:-$HOME/.codex}/skills/destiny-rolls"
PREF_HOME="${D2_CONFIG_HOME:-$HOME/.config/d2}"

install -d "$CLI_HOME" "$BIN_HOME" "$SKILL_HOME/references" "$SKILL_HOME/agents" "$SKILL_HOME/scripts" "$PREF_HOME"
install -m 755 "$ROOT/cli/destiny" "$CLI_HOME/destiny"
install -m 755 "$ROOT/cli/destiny.py" "$CLI_HOME/destiny.py"
install -m 644 "$ROOT/cli/perk_eval.py" "$CLI_HOME/perk_eval.py"
ln -sfn "$CLI_HOME/destiny" "$BIN_HOME/destiny"

install -m 644 "$ROOT/skills/destiny-rolls/SKILL.md" "$SKILL_HOME/SKILL.md"
install -m 644 "$ROOT/skills/destiny-rolls/references/setup.md" "$SKILL_HOME/references/setup.md"
install -m 644 "$ROOT/skills/destiny-rolls/references/bungie-data.md" "$SKILL_HOME/references/bungie-data.md"
install -m 644 "$ROOT/skills/destiny-rolls/agents/openai.yaml" "$SKILL_HOME/agents/openai.yaml"
install -m 755 "$ROOT/scripts/inspect_rolls.py" "$SKILL_HOME/scripts/inspect_rolls.py"

if [ -f "$ROOT/config/preferences.local.md" ]; then
  install -m 600 "$ROOT/config/preferences.local.md" "$PREF_HOME/preferences.md"
elif [ ! -f "$PREF_HOME/preferences.md" ] && [ ! -f "$PREF_HOME/preferences.yaml" ]; then
  install -m 600 "$ROOT/config/preferences.example.md" "$PREF_HOME/preferences.md"
fi

if [ -f "$ROOT/config/actions.local.yaml" ]; then
  install -m 600 "$ROOT/config/actions.local.yaml" "$PREF_HOME/actions.yaml"
elif [ ! -f "$PREF_HOME/actions.yaml" ]; then
  install -m 600 "$ROOT/config/actions.example.yaml" "$PREF_HOME/actions.yaml"
fi

if [ "${DESTINY_SKIP_GLOBAL_LINK:-0}" != "1" ] && [ -d /opt/homebrew/bin ] && [ -w /opt/homebrew/bin ]; then
  ln -sfn "$CLI_HOME/destiny" /opt/homebrew/bin/destiny
fi

if [ -f "$PREF_HOME/preferences.md" ]; then
  ACTIVE_PREFERENCES="$PREF_HOME/preferences.md"
elif [ -f "$PREF_HOME/preferences.yaml" ]; then
  ACTIVE_PREFERENCES="$PREF_HOME/preferences.yaml (legacy)"
else
  ACTIVE_PREFERENCES="none"
fi

printf 'Installed Destiny CLI: %s\n' "$CLI_HOME"
printf 'Installed Codex skill: %s\n' "$SKILL_HOME"
printf 'Active player preferences: %s\n' "$ACTIVE_PREFERENCES"
printf 'Active action policy: %s\n' "$PREF_HOME/actions.yaml"
printf 'If destiny is not on PATH, add %s to PATH.\n' "$BIN_HOME"
