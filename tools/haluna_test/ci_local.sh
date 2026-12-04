#!/usr/bin/env bash
# Local stand-in for the GitHub CI job (.github/workflows/build.yml): builds the committed
# state (HEAD) in a fresh checkout with the same settings as CI, so nothing that only exists
# in the working tree or in old build files can hide an error.
#
# Usage:  tools/haluna_test/ci_local.sh [build-dir]      (default: /tmp/haluna_ci)
# Exit code 0 = CI would pass.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
DIR="${1:-/tmp/haluna_ci}"
# a detached git worktree of HEAD: real git history like actions/checkout (the build checks for it)
git -C "$ROOT" worktree remove --force "$DIR" 2>/dev/null || true
rm -rf "$DIR"
git -C "$ROOT" worktree prune
git -C "$ROOT" worktree add --detach --quiet "$DIR" HEAD
# git lfs files (e.g. *.party) come out of git archive as pointers: take the real files
git -C "$ROOT" lfs ls-files -n 2>/dev/null | while read -r f; do cp "$ROOT/$f" "$DIR/$f"; done || true
cd "$DIR"
export GAME_REVISION=0 GAME_LANGUAGE=ENGLISH COMPARE=0 UNUSED_ERROR=1 DEPRECATED_ERROR=1 GAME_VERSION=EMERALD
start=$(date +%s)
if make -j"$(nproc)" -O all > build.log 2>&1; then
    echo "CI (local): PASSED in $(( $(date +%s) - start ))s - $(git -C "$ROOT" rev-parse --short HEAD)"
    ls -l pokeemerald.gba
else
    echo "CI (local): FAILED - last lines of $DIR/build.log:"
    grep -E "error|Error" build.log | head -20
    tail -20 build.log
    exit 1
fi
