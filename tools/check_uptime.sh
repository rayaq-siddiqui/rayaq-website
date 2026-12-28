#!/usr/bin/env bash
# Checks the live site from GitHub Actions (.github/workflows/uptime.yml). While it is down there is one
# open "outage" issue assigned to the owner, which makes GitHub email them; it is closed on recovery.
set -euo pipefail

URL="${UPTIME_URL:-https://rayaq.ca/health}"
OWNER="${UPTIME_OWNER:-rayaq-siddiqui}"
ATTEMPTS="${UPTIME_ATTEMPTS:-5}"
# Together the attempts outlast the restart in a deploy, which must not raise an alert.
WAIT="${UPTIME_WAIT:-30}"

healthy=""
problem=""
for attempt in $(seq 1 "$ATTEMPTS"); do
  if problem=$(curl -fsS --max-time 15 -o /dev/null "$URL" 2>&1); then
    healthy=1
    break
  fi
  echo "Attempt $attempt of $ATTEMPTS failed: $problem"
  [ "$attempt" = "$ATTEMPTS" ] || sleep "$WAIT"
done

issue=$(gh issue list --state open --label outage --author "app/github-actions" --json number --jq '.[0].number // empty')

if [ -n "$healthy" ]; then
  echo "$URL is healthy"
  if [ -n "$issue" ]; then
    gh issue close "$issue" --comment "The site is answering again as of $(date -u '+%Y-%m-%d %H:%M UTC')."
  fi
  exit 0
fi

if [ -n "$issue" ]; then
  echo "Still down; issue $issue is already open"
  exit 0
fi

gh label create outage --color B60205 --description "The live site stopped answering" --force
gh issue create --title "rayaq.ca is down" --label outage --assignee "$OWNER" --body "$URL failed $ATTEMPTS checks in a row, last at $(date -u '+%Y-%m-%d %H:%M UTC').

Last error: \`$problem\`

This issue closes itself when the site answers again."
