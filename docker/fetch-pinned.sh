#!/bin/sh
set -eu

die() {
    printf 'fetch-pinned: %s\n' "$*" >&2
    exit 1
}

[ "$#" -eq 3 ] || die "usage: fetch-pinned <lock file> <name> <destination>"
lock=$1
name=$2
dest=$3

entry=$(awk -v name="$name" '$1 == name { print $2, $3 }' "$lock")
[ -n "$entry" ] || die "no entry named '$name' in $lock"
url=${entry% *}
sha=${entry#* }

printf '%s\n' "$sha" | grep -Eq '^[0-9a-f]{40}$' \
    || die "pin for $name must be a full 40-hex commit, got '$sha'"

git clone --quiet --no-checkout "$url" "$dest" \
    || die "could not clone $name from $url"
git -C "$dest" -c advice.detachedHead=false checkout --quiet "$sha^{commit}" \
    || die "commit $sha for $name not found at $url"

actual=$(git -C "$dest" rev-parse HEAD)
[ "$actual" = "$sha" ] \
    || die "$name expected commit $sha, checked out $actual"

printf '%s %s %s\n' "$name" "$url" "$actual"
