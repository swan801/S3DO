#!/usr/bin/env bash
set -euo pipefail
ROOT="${1:-S3DO_V3_Transaction_Test}"
rm -rf -- "$ROOT"
mkdir -p "$ROOT/Models/Incoming/Test_Ryobi_Holder/files"
mkdir -p "$ROOT/Models/Workshop"
printf 'solid test\nendsolid test\n' > "$ROOT/Models/Incoming/Test_Ryobi_Holder/files/holder.stl"
printf 'Transaction test library created at: %s\n' "$ROOT"
printf 'Source model: %s\n' "$ROOT/Models/Incoming/Test_Ryobi_Holder"
