#!/bin/bash
# Self-test: scan.py must find every planted violation in selftest/bad-fixture.
# Run after any change to scan.py:  bash audit-kit/selftest/run.sh
K="$(cd "$(dirname "$0")/.." && pwd)"; T="$(mktemp -d)"
python3 -I "$K/scan.py" "$K/selftest/bad-fixture" --out "$T/scan.md" >/dev/null || { echo "scan.py crashed"; exit 1; }
miss=0
while IFS= read -r want; do
  case "$want" in
    ''|\#*) continue;;
    '!'*) if grep -qF -- "${want#!}" "$T/scan.md"; then echo "FALSE POSITIVE: ${want#!}"; miss=$((miss+1)); fi; continue;;
  esac
  grep -qF -- "$want" "$T/scan.md" || { echo "MISSING: $want"; miss=$((miss+1)); }
done < "$K/selftest/expected.txt"
total=$(grep -cv '^\s*\(#\|$\)' "$K/selftest/expected.txt")
echo "selftest: $((total-miss))/$total expected detections found"; rm -r "$T"; [ $miss -eq 0 ]
