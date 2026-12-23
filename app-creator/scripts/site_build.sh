#!/usr/bin/env bash
# Reproduce the build Skills IL runs on a submission, from anywhere inside the App's repository:
#   bash <skill>/scripts/site_build.sh
# It builds the LAST COMMIT (not the working folder) in a temporary folder, installing with
# `npm ci --ignore-scripts --no-audit --no-fund` and building with no environment variables, no
# ~/.npmrc and no .env file, which is how skills-il/app-checks builds it. Your own node_modules and
# .next are untouched.
# Exit 0: the build passed. Non-zero: not a git repository, uncommitted changes, or the install or
# build failed (the install's or build's own exit code is passed through).
ROOT=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "Run this inside the App's git repository."; exit 1; }
cd "$ROOT" || exit 1
[ -f package.json ] || { echo "No package.json at the repository root ($ROOT)."; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "Commit your changes first: this builds the last commit."; exit 1; }
case "$(node -v 2>/dev/null)" in
  v22.*) ;;
  *) echo "Note: the site builds with Node 22; you have $(node -v 2>/dev/null || echo 'no node')." ;;
esac
D=$(mktemp -d)
H=$(mktemp -d)
trap 'rm -rf "$D" "$H"' EXIT
git archive HEAD | tar -x -C "$D" && (cd "$D" \
  && env -i PATH="$PATH" HOME="$H" npm ci --ignore-scripts --no-audit --no-fund \
  && env -i PATH="$PATH" HOME="$H" CI=1 NEXT_TELEMETRY_DISABLED=1 npx --no-install next build)
s=$?
[ "$s" -eq 0 ] && echo "SITE BUILD OK" || echo "SITE BUILD FAILED (exit $s)"
exit "$s"
