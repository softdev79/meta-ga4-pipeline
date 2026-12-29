#!/usr/bin/env bash
# What do the web server logs say? Only grep, sort, uniq and awk, so it works on every server without installing anything.
#
#   ./logreport.sh access.log [more.log.gz ...]        reads the log format of nginx with the time of every request at the end
source "$(dirname "$(readlink -f "$0")")/lib.sh"

(($#)) || { sed -n '2,/^source/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 2; }
for f in "$@"; do [[ -r $f ]] || die "I cannot read $f"; done

# One visitor line becomes:   address  minute  method  path-without-numbers  status  milliseconds
clean=$(mktemp)
trap 'rm -f "$clean"' EXIT
for f in "$@"; do if [[ $f == *.gz ]]; then zcat "$f"; else cat "$f"; fi; done |
  awk 'match($0, /"[A-Z]+ [^"]* HTTP/) {
         split(substr($0, RSTART + 1, RLENGTH - 1), ask, " ")
         rest = substr($0, RSTART + RLENGTH); split(rest, r, " ")
         path = ask[2]; sub(/\?.*/, "", path); gsub(/\/[0-9]+/, "/N", path)
         print $1, substr($4, 2, 17), ask[1], path, r[2], int($NF * 1000 + 0.5); next }
       { odd++ } END { if (odd) print odd " lines were not readable" > "/dev/stderr" }' >"$clean"
[[ -s $clean ]] || die "No readable lines."

section() { printf '\n%s\n' "$1"; }
awk '{ n++; if ($5 >= 500) bad++; if ($5 == 429) slow++ } END { printf "%d requests, %d server errors (%.2f%%), %d times \"too many requests\"\n", n, bad, bad * 100 / n, slow }' "$clean"

section "Slowest addresses (95% are faster than this)"
sort -k3,4 -k6,6n "$clean" | awk '
  function show() { if (n >= 20) printf "%6d ms  %6d requests  %s\n", ms[int(n * 0.95 + 0.999)], n, key }
  { k = $3 " " $4 } k != key { show(); key = k; n = 0 } { ms[++n] = $6 } END { show() }' | sort -rn | first 5

section "Server errors"
awk '$5 >= 500 { c[$5 " " $3 " " $4]++ } END { for (k in c) printf "%6d  %s\n", c[k], k }' "$clean" | sort -rn | first 5
section "The worst minutes"
awk '$5 >= 500 { c[$2]++ } END { for (k in c) printf "%6d errors  %s\n", c[k], k }' "$clean" | sort -k1,1rn -k3 | first 3
section "Busiest visitors"
awk '{ print $1 }' "$clean" | sort | uniq -c | sort -rn | first 5
section "Somebody guesses passwords? (20 or more failed logins)"
awk '$4 ~ /\/login$/ && $5 == 401 { bad[$1]++ } $4 ~ /\/login$/ && $5 == 200 { good[$1]++ }
     END { for (a in bad) if (bad[a] >= 20) printf "%6d  %s%s\n", bad[a], a, (good[a] ? "   AND THEN GOT IN: change this password now" : "") }' "$clean" | sort -rn
