#!/bin/bash
# retook-guard: stops a commit or a push that has files of the private folder in it, or a word of its never-public.txt.
# studio/private copies this file to .git/hooks/pre-commit and pre-push. It runs only on your computer.
R="$(git rev-parse --show-toplevel)" || exit 1; H="$(git config --get retook.home || echo "$R/private")"; L="$H/never-public.txt"; bad=0
W="$(grep -vE '^[[:space:]]*(#|$)' "$L" 2>/dev/null | paste -sd'|' -)"
no() { printf '\nSTOPPED, nothing was sent. %s\n' "$1" >&2; bad=1; }
words() { [ -n "$W" ] || return 0; local hit; hit="$(grep -niE -- "$W" <<<"$1" | cut -c1-200 | head -8)"; [ -z "$hit" ] || no "Words of never-public.txt in $2:
$hit"; }
echo | grep -E -- "${W:-x}" >/dev/null 2>&1; [ $? -le 1 ] || { no "$L has a line that can't be read as a search pattern (put a \\ before signs like + * ( ) [ ] ?)."; W=; }
paths() { local hit; hit="$(grep -E '^(private(/|$)|CLAUDE\.local\.md$)' <<<"$1" | sort -u | head -8)"; [ -z "$hit" ] || no "Private files in $2:
$hit"; }
added() { grep -E '^\+' <<<"$1" | grep -vE '^\+\+\+ '; }
case "${1:-$(basename "$0")}" in
  pre-commit)
    f="$(git diff --cached --name-only)"; paths "$f" "this commit"; words "$f" "the file names of this commit"; words "$(added "$(git diff --cached --no-color -U0)")" "this commit";;
  *) while read -r _ sha ref _; do
      [[ "$sha" =~ ^0+$ ]] && continue                                   # a branch is deleted
      new="$(git rev-list "$sha" --not --remotes=origin --remotes=upstream)"; [ -n "$new" ] || continue
      f="$(git log --no-walk --stdin -m --name-only --format= <<<"$new")"; paths "$f" "$ref"; words "$f" "the file names of $ref"; words "$ref" "the name of the branch"
      words "$(git log --no-walk --stdin --format='%an %ae %cn %ce%n%B' <<<"$new")" "the message or the author of a commit in $ref"
      words "$(added "$(git log --no-walk --stdin -m -p --no-color -U0 --format= <<<"$new")")" "$ref"
    done;;
esac
exit $bad
