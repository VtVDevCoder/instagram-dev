#!/usr/bin/env bash
# Publish due items from the owner's own computer, run by cron.
#   */5 8-19 * * * /path/to/instagram-dev/scripts/publish-cron.sh
# Reads IG_ACCESS_TOKEN from the repo's git-ignored .env. Set DRY_RUN=1 to test without publishing.
# Log: ~/.local/state/instagram-dev/publish.log
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
state="${XDG_STATE_HOME:-$HOME/.local/state}/instagram-dev"
mkdir -p "$state"
exec >>"$state/publish.log" 2>&1
exec 9>"$state/publish.lock"
flock -n 9 || exit 0  # a previous run is still going

cd "$repo"
log() { echo "$(date '+%F %T') $*"; }
notify() { command -v notify-send >/dev/null && DISPLAY="${DISPLAY:-:0}" notify-send "instagram-dev" "$1" || true; }

[ "$(git branch --show-current)" = develop ] || { log "not on develop, skipping"; exit 0; }
git pull -q --rebase --autostash || { log "git pull failed"; notify "git pull falhou, veja publish.log"; exit 1; }

[ -f .env ] || { log "no .env with IG_ACCESS_TOKEN"; notify "Falta o .env com o token"; exit 1; }
set -a; . ./.env; set +a

if [ "${DRY_RUN:-0}" = 1 ]; then
  cp schedule.json "$state/schedule.dry.json"
  python3 scripts/schedule.py reschedule
  python3 scripts/schedule.py publish-due
  cp "$state/schedule.dry.json" schedule.json
  exit 0
fi

moved="$(python3 scripts/schedule.py reschedule)"
[ -z "$moved" ] || { log "$moved"; notify "Reagendado: $moved"; }

due="$(python3 scripts/schedule.py due)"
if [ -n "$due" ]; then
  log "due: $due"
  python3 scripts/schedule.py publish-due --yes || true
  if grep -q '"status": "failed"' <(git diff schedule.json); then notify "Falha ao publicar, veja schedule.json"; else notify "Publicado: $due"; fi
fi

git diff --quiet schedule.json && exit 0
git commit -q -m "chore: record publish and reschedule from local cron" schedule.json
git -c push.negotiate=true push -q || { log "push failed"; notify "Publicou, mas o push falhou"; }
log "done"
