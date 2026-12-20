#!/usr/bin/env bash
# publish-comments.sh — last step of ci-code-review, no model involved (no token cost).
#
#   1. merge  {DIR}/*-comments.json  ->  {DIR}/comments.json   (validated, deduplicated, sorted)
#   2. publish {DIR}/summary.md + comments.json as ONE review on the PR/MR
#   3. gate: exit 1 when comments.json holds a 🔴 blocker (after publishing), 0 otherwise
#
# Needs: bash, jq, awk, and gh (GitHub) or curl (GitLab).
# Usage: publish-comments.sh [--dir /tmp/review] [--pr N] [--repo owner/name] [--sha HEAD_SHA]
#                            [--host github|gitlab] [--hostname github.example.com] [--dry-run]
# Without --pr (or with --dry-run) it only merges and prints what it would publish.
# Auth: GH_TOKEN / GH_ENTERPRISE_TOKEN (gh), or GITLAB_TOKEN with CI_API_V4_URL / CI_PROJECT_ID.
set -euo pipefail

DIR=/tmp/review PR="" REPO="" SHA="" HOST="" HOSTNAME_="" DRY=0
MARKER='<!-- ci-code-review -->'
while [ $# -gt 0 ]; do
  case "$1" in
    --dir) DIR=$2; shift 2 ;;
    --pr) PR=$2; shift 2 ;;
    --repo) REPO=$2; shift 2 ;;
    --sha) SHA=$2; shift 2 ;;
    --host) HOST=$2; shift 2 ;;
    --hostname) HOSTNAME_=$2; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
[ -d "$DIR" ] || { echo "no review directory: $DIR" >&2; exit 2; }
command -v jq >/dev/null || { echo "jq is required" >&2; exit 2; }

NOTES=$(mktemp); trap 'rm -f "$NOTES"' EXIT

# ---------- 1. merge ----------
valid=()
for f in "$DIR"/*-comments.json; do
  [ -e "$f" ] || continue
  if jq -e 'type=="array"' "$f" >/dev/null 2>&1; then valid+=("$f")
  else echo "- ⚠️ \`$(basename "$f")\` is not a valid JSON array: its comments are lost" >> "$NOTES"; fi
done
if [ ${#valid[@]} -gt 0 ]; then raw=$(jq -s '[.[][]]' "${valid[@]}"); else raw='[]'; fi

# keep well-formed entries only, normalised to the 4 fields
clean=$(jq '[.[] | select((.path|type)=="string" and (.path|length)>0 and (.line|type)=="number" and .line>0 and (.body|type)=="string" and (.body|length)>0)
            | {path, line:(.line|floor), side:"RIGHT", body}]' <<<"$raw")
# keep entries whose file is part of the diff snapshot
missing='[]'
while IFS= read -r p; do
  [ -f "$DIR/snapshot/$p" ] || [ -f "$DIR/snapshot/$p.diff" ] || missing=$(jq -c --arg p "$p" '. + [$p]' <<<"$missing")
done < <(jq -r '.[].path' <<<"$clean" | sort -u)
merged=$(jq --argjson m "$missing" '[.[] | select(.path as $p | $m | index($p) | not)] | unique_by([.path,.line,.body]) | sort_by([.path,.line])' <<<"$clean")
printf '%s\n' "$merged" > "$DIR/comments.json"

total_in=$(jq length <<<"$raw"); total=$(jq length <<<"$merged")
[ "$total_in" -eq "$total" ] || echo "- ℹ️ $((total_in - total)) comment(s) dropped (malformed, unknown file or duplicate)" >> "$NOTES"
blockers=$(jq '[.[] | select(.body | startswith("🔴"))] | length' <<<"$merged")
echo "merged $total comment(s) into $DIR/comments.json ($blockers blocker(s))"

# ---------- 2. split: comments on a changed line vs the others ----------
valid_lines() { # new-file line numbers visible in a unified diff (changed + context lines)
  awk '/^@@/ { match($0, /\+[0-9]+/); n = substr($0, RSTART+1, RLENGTH-1) + 0; inh = 1; next }
       !inh { next }
       /^\+/ || /^ / { print n; n++ }' "$1"
}
lines_map='{}'
while IFS= read -r p; do
  d="$DIR/snapshot/$p.diff"; [ -f "$d" ] || continue
  lines_map=$(jq -c --arg p "$p" --argjson l "$(valid_lines "$d" | jq -s .)" '. + {($p): $l}' <<<"$lines_map")
done < <(jq -r '.[].path' <<<"$merged" | sort -u)
placed=$(jq --argjson m "$lines_map" '[.[] | select(.line as $l | ($m[.path] // []) | index($l))]' <<<"$merged")
unplaced=$(jq --argjson m "$lines_map" '[.[] | select(.line as $l | ($m[.path] // []) | index($l) | not)]' <<<"$merged")

body="$MARKER"$'\n'
[ -f "$DIR/summary.md" ] && body+=$(cat "$DIR/summary.md") || body+="# CI Code Review Summary"
if [ "$(jq length <<<"$unplaced")" -gt 0 ]; then
  body+=$'\n\n**Not on a changed line**\n'
  body+=$(jq -r '.[] | "- `\(.path):\(.line)` \(.body | gsub("\n"; " "))"' <<<"$unplaced")
fi
[ -s "$NOTES" ] && body+=$'\n\n'"$(cat "$NOTES")"

if [ "$DRY" = 1 ] || [ -z "$PR" ]; then
  echo "dry run: $(jq length <<<"$placed") inline, $(jq length <<<"$unplaced") in the summary, nothing posted"
  printf '%s\n' "$body" > "$DIR/review-body.md"
else
  # ---------- 3. publish ----------
  remote=$(git remote get-url origin 2>/dev/null || true)
  if [ -z "$HOST" ]; then
    if [ -n "${CI_MERGE_REQUEST_IID:-}" ] || [[ "$remote" == *gitlab* ]]; then HOST=gitlab; else HOST=github; fi
  fi
  if [ "$HOST" = github ]; then
    command -v gh >/dev/null || { echo "gh is required" >&2; exit 2; }
    [ -n "$REPO" ] || REPO="${GITHUB_REPOSITORY:-$(sed -E 's#(.*[:/])([^/]+/[^/]+)$#\2#; s#\.git$##' <<<"$remote")}"
    if [ -z "$HOSTNAME_" ]; then
      h=$(sed -E 's#^(https?://|git@|ssh://git@)([^/:]+).*#\2#' <<<"$remote")
      [ "$h" != github.com ] && HOSTNAME_=$h
    fi
    GH=(gh api); [ -n "$HOSTNAME_" ] && GH+=(--hostname "$HOSTNAME_")
    [ -n "$SHA" ] || SHA=$("${GH[@]}" "repos/$REPO/pulls/$PR" --jq .head.sha)
    if "${GH[@]}" "repos/$REPO/pulls/$PR/reviews" --paginate \
         --jq "[.[] | select(.commit_id==\"$SHA\" and (.body|contains(\"$MARKER\")))] | length" | grep -qE '^[1-9]'; then
      echo "a review already exists for $SHA: nothing to publish"
    else
      payload=$(mktemp)
      jq -n --arg sha "$SHA" --arg body "$body" --argjson c "$placed" \
        '{commit_id:$sha, event:"COMMENT", body:$body, comments:$c}' > "$payload"
      "${GH[@]}" "repos/$REPO/pulls/$PR/reviews" --method POST --input "$payload" --jq '.html_url,.state'
      rm -f "$payload"
    fi
  else
    : "${GITLAB_TOKEN:?GITLAB_TOKEN is required}" "${CI_API_V4_URL:?}" "${CI_PROJECT_ID:?}"
    API="$CI_API_V4_URL/projects/$CI_PROJECT_ID/merge_requests/$PR"
    refs=$(curl -sf -H "PRIVATE-TOKEN: $GITLAB_TOKEN" "$API" | jq -c .diff_refs)
    while IFS= read -r c; do
      curl -sf -X POST -H "PRIVATE-TOKEN: $GITLAB_TOKEN" "$API/discussions" \
        --data-urlencode "body=$(jq -r .body <<<"$c")" \
        --data-urlencode "position[position_type]=text" \
        --data-urlencode "position[base_sha]=$(jq -r .base_sha <<<"$refs")" \
        --data-urlencode "position[start_sha]=$(jq -r .start_sha <<<"$refs")" \
        --data-urlencode "position[head_sha]=$(jq -r .head_sha <<<"$refs")" \
        --data-urlencode "position[new_path]=$(jq -r .path <<<"$c")" \
        --data-urlencode "position[new_line]=$(jq -r .line <<<"$c")" >/dev/null \
        || echo "⚠️ could not post $(jq -r '"\(.path):\(.line)"' <<<"$c")" >&2
    done < <(jq -c '.[]' <<<"$placed")
    curl -sf -X POST -H "PRIVATE-TOKEN: $GITLAB_TOKEN" "$API/notes" --data-urlencode "body=$body" >/dev/null
    echo "published $(jq length <<<"$placed") discussion(s) and the summary on MR $PR"
  fi
fi

# ---------- gate ----------
if [ "$blockers" -gt 0 ]; then echo "GATE FAILED: $blockers blocker(s)"; exit 1; fi
echo "GATE PASSED"
