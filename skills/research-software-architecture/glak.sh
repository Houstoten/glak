#!/bin/sh
# Finds and shows pages of this folder. Reads only files next to it: no network, nothing is written.
#   sh glak.sh search "WORDS" ["OTHER WORDS"...]      the best pages and patterns for each text
#   sh glak.sh view ID [ID...]                           the short part of each page, or a pattern card
#   sh glak.sh full ID                                   a whole page
#   sh glak.sh agents-line                               the optional text for AGENTS.md; prints it, adds nothing
dir=$(CDPATH= cd -- "$(dirname "$0")" && pwd)/evidence
find_file() {
  case $1 in *[!a-z0-9-]*|'') echo "Not an id: $1" >&2; return 1;; esac
  for f in "$dir/$1.md" "$dir/patterns/$1.md"; do [ -f "$f" ] && { echo "$f"; return 0; }; done
  echo "No page or pattern has the id $1. Use search first." >&2; return 1
}
cmd=$1; [ $# -gt 0 ] && shift
case $cmd in
search)
  [ -n "$*" ] || { echo 'Usage: glak.sh search "words"' >&2; exit 2; }
  for query in "$@"; do
  [ $# -gt 1 ] && echo "===== $query"
  printf '%s\n' "$query" | LC_ALL=C awk -F '\t' '
    function stem(w,   i, n, s) {
      n = split("ings ing edly ed ies es s ly", end, " ")
      for (i = 1; i <= n; i++) { s = end[i]
        if (length(w) - length(s) >= 3 && substr(w, length(w) - length(s) + 1) == s) {
          w = substr(w, 1, length(w) - length(s)) (s == "ies" ? "y" : ""); break } }
      if (length(w) > 3 && w ~ /e$/) w = substr(w, 1, length(w) - 1)
      if (length(w) > 3 && substr(w, length(w)) == substr(w, length(w) - 1, 1) && w !~ /[aeiousl]$/) w = substr(w, 1, length(w) - 1)
      return w }
    FNR == NR { line = line " " tolower($0); next }
    $1 == "S" { n = split($2, x, " "); for (i = 1; i <= n; i++) stop[x[i]] = 1
      gsub(/[^a-z0-9]+/, " ", line); n = split(line, q, " "); for (i = 1; i <= n; i++) if (length(q[i]) > 1 && !(q[i] in stop)) want[stem(q[i])] = 1; next }
    $1 == "D" { kind[$2] = $3; text[$2] = $4; next }
    $1 == "T" && ($2 in want) { m = split($3, x, " "); for (i = 1; i <= m; i++) { split(x[i], y, ":"); score[y[1]] += int(y[2] * 100 + 0.5) } }
    END {
      top("page", 5, "Pages:"); top("pattern", 3, "Patterns:")
      if (!shown) print "Nothing found. Search with other English words, or read evidence/INDEX.md." }
    function top(k, max, title,   c, i, best) {
      for (c = 0; c < max; c++) { best = ""
        for (i in score) if (kind[i] == k && (best == "" || score[i] > score[best] || (score[i] == score[best] && text[i] < text[best]))) best = i
        if (best == "") return
        if (!c) print title
        print "- " text[best]; delete score[best]; shown = 1 } }
  ' - "$dir/search-1.tsv" "$dir/search-2.tsv"
  done;;
view)
  [ $# -gt 0 ] || { echo 'Usage: glak.sh view ID [ID...]' >&2; exit 2; }
  bad=0; for i in "$@"; do f=$(find_file "$i") || { bad=1; continue; }
    echo "===== $i"
    case $f in */patterns/*) cat "$f";; *) awk '/^## / && seen { exit } /^## In short/ { seen = 1 } { print }' "$f";; esac
  done; exit $bad;;
agents-line) cat <<'TEXT'
## Architecture decisions
Before the first change that involves a choice that is hard to undo, use the skill `research-software-architecture` once, then go on with the work. Such choices are: how data is stored or moved, work that must not get lost or run twice, payments, login and permissions, separate data for each customer, an interface that others will use, background work between parts, splitting or joining services, the structure of a larger new product, and restructuring a whole codebase. Not for small tools and pages, fixes, small features, tidying one file or function, scripts and questions about existing code.
TEXT
;;
full) f=$(find_file "${1:-}") || exit 1; cat "$f";;
*) sed -n '2,6s/^# \{0,1\}//p' "$0"; exit 2;;
esac
