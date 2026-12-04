#!/bin/bash
for ko in "$@"; do
  printf "%-22s " "$(basename "$ko")"
  file -b "$ko" | grep -oE "ELF 64-bit LSB relocatable, x86-64|ELF 32-bit" | head -1
done
