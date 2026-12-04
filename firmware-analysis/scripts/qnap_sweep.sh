#!/bin/bash
for ko in "$@"; do
  echo "=== $(basename "$ko") ==="
  strings "$ko" | grep -E "^vermagic=" | head -1
  strings "$ko" | grep -E "^depends=" | head -1
  strings "$ko" | grep -E "^license=" | head -1
  strings "$ko" | grep -E "^srcversion=" | head -1
done
