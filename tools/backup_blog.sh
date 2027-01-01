#!/usr/bin/env bash
# Encrypts a blog dump and saves it on the blog-backups branch, if it changed.
# Usage: BLOG_BACKUP_PASSPHRASE=… tools/backup_blog.sh blog.json
# The repository is public, so nothing here may print the dump or save it unencrypted.
set -euo pipefail

branch=blog-backups
dump=$1

if [ "${#BLOG_BACKUP_PASSPHRASE}" -lt 20 ]; then
  echo "::error::The blog is not backed up. Add a BLOG_BACKUP_PASSPHRASE secret of 20 characters or more." >&2
  exit 1
fi
if ! python3 -c 'import json, sys; sys.exit(not json.load(open(sys.argv[1]))["posts"])' "$dump" 2>/dev/null; then
  echo "::error::The dump has no posts in it, so the last backup was kept." >&2
  exit 1
fi

work=$(mktemp -d)
export GNUPGHOME="$work/gnupg"
mkdir -m 700 "$GNUPGHOME"
cleanup() {
  git worktree remove --force "$work/branch" 2>/dev/null || true
  rm -rf "$work"
}
trap cleanup EXIT

with_passphrase() {
  gpg --batch --yes --quiet --no-symkey-cache --pinentry-mode loopback --passphrase-fd 3 "$@" 3<<<"$BLOG_BACKUP_PASSPHRASE"
}

if git ls-remote --exit-code --heads origin "$branch" >/dev/null; then
  git fetch --quiet --depth 1 origin "$branch"
  git worktree add --quiet --detach "$work/branch" FETCH_HEAD
  if with_passphrase --decrypt "$work/branch/blog.json.gpg" 2>/dev/null | cmp -s - "$dump"; then
    echo "The blog has not changed since the last backup."
    exit 0
  fi
else
  git worktree add --quiet --detach "$work/branch"
  git -C "$work/branch" checkout --quiet --orphan "$branch-new"
  git -C "$work/branch" rm -rfq --ignore-unmatch .
fi

with_passphrase --symmetric --cipher-algo AES256 --s2k-digest-algo SHA512 --s2k-count 65011712 \
  --output "$work/branch/blog.json.gpg" "$dump"
with_passphrase --decrypt "$work/branch/blog.json.gpg" | cmp - "$dump"

git -C "$work/branch" add blog.json.gpg
git -C "$work/branch" \
  -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' \
  commit --quiet -m "backup: the blog on $(date -u +%F)"
git -C "$work/branch" push --quiet origin "HEAD:refs/heads/$branch"
echo "Saved a new backup on $branch."
