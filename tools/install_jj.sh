#!/usr/bin/env bash
# Installs jj on a Linux container and sets this clone up for it. Safe to run again.
set -euo pipefail
version=0.48.0
case "$(uname -m)" in
  x86_64) arch=x86_64 sha=8b9f6a597d9c06a6e12cc4462438ce0b19c8bf493344423f8d66a099601ffd2e ;;
  aarch64 | arm64) arch=aarch64 sha=70e76772b37f5ef6bab8f896958b9bff9c9ace880b7219f7ca22a31887603dd9 ;;
  *) echo "No pinned jj build for $(uname -m)" >&2; exit 1 ;;
esac
cd "$(dirname "$0")/.."

if ! command -v jj >/dev/null; then
  [ "$(uname -s)" = Linux ] || { echo "Install jj first: brew install jj" >&2; exit 1; }
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT
  curl -fsSL --retry 3 -o "$tmp/jj.tgz" \
    "https://github.com/jj-vcs/jj/releases/download/v$version/jj-v$version-$arch-unknown-linux-musl.tar.gz"
  echo "$sha  $tmp/jj.tgz" | sha256sum -c --quiet
  tar -xzf "$tmp/jj.tgz" -C "$tmp" ./jj
  install -m 755 "$tmp/jj" /usr/local/bin/jj
fi

# jj reads a shallow clone's oldest commit as a root, so main can look diverged.
[ "$(git rev-parse --is-shallow-repository)" = false ] || git fetch -q --unshallow origin
name="Rayaq Siddiqui" email=rayaq05@hotmail.com
[ -d .jj ] || jj git init --colocate --config "user.name=$name" --config "user.email=$email" 2>/dev/null
jj config set --repo user.name "$name" 2>/dev/null
jj config set --repo user.email "$email" 2>/dev/null
jj bookmark track main --remote=origin >/dev/null 2>&1 || true
jj git fetch
jj status
