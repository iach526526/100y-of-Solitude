#!/usr/bin/env bash
# upload to File Browser: gemma4/submission/
set -euo pipefail

BASE='https://team12-llmupload.genai.nchc.org.tw'
USER='team12'
PASS='gzgH8iMUv7BM'
REMOTE_DIR='gemma4/submission'
CHECK_SHA=0

usage() {
  echo "usage: $0 [-c] <file> [more files...]"
  echo "  -c  also verify sha256 via download (slow for big files)"
  exit 1
}

[[ $# -ge 1 ]] || usage
if [[ "${1:-}" == "-c" ]]; then CHECK_SHA=1; shift; fi
[[ $# -ge 1 ]] || usage

TOKEN=$(curl -sS -f -X POST "$BASE/api/login" \
  -H 'Content-Type: application/json' \
  -d "{\"username\":\"$USER\",\"password\":\"$PASS\"}")

upload_one() {
  local src="$1"
  local name remote local_size remote_size lsha rsha
  [[ -f "$src" ]] || { echo "missing: $src"; return 1; }
  name=$(basename "$src")
  remote="$REMOTE_DIR/$name"
  local_size=$(wc -c < "$src" | tr -d ' ')

  echo "==> upload $src -> /$remote ($local_size bytes)"
  curl -sS -f -X POST \
    -H "X-Auth: $TOKEN" \
    -H 'Content-Type: application/octet-stream' \
    --data-binary @"$src" \
    "$BASE/api/resources/$remote?override=true" >/dev/null

  remote_size=$(curl -sS -f -H "X-Auth: $TOKEN" \
    "$BASE/api/resources/$remote" | python3 -c 'import sys,json; print(json.load(sys.stdin)["size"])')

  if [[ "$local_size" != "$remote_size" ]]; then
    echo "FAIL size local=$local_size remote=$remote_size"
    return 1
  fi
  echo "OK size=$remote_size"

  if [[ "$CHECK_SHA" -eq 1 ]]; then
    lsha=$(shasum -a 256 "$src" | awk '{print $1}')
    rsha=$(curl -sS -f -H "X-Auth: $TOKEN" "$BASE/api/raw/$remote" | shasum -a 256 | awk '{print $1}')
    if [[ "$lsha" != "$rsha" ]]; then
      echo "FAIL sha local=$lsha remote=$rsha"
      return 1
    fi
    echo "OK sha=$rsha"
  fi
}

fail=0
for f in "$@"; do
  upload_one "$f" || fail=1
done
exit "$fail"
