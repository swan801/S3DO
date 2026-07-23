#!/usr/bin/env bash
set -euo pipefail
ROOT="${1:-S3DO_V3_Test_Library}"
rm -rf "$ROOT"
mkdir -p \
  "$ROOT/Models/Workshop/Ryobi Battery Holder V2/files" \
  "$ROOT/Models/Workshop/Drill Bit Organizer/files" \
  "$ROOT/Models/Gridfinity/Gridfinity Bin 2x2/files" \
  "$ROOT/Models/Electronics/Arduino Case/files" \
  "$ROOT/Models/Printer/Benchy Calibration/files"
touch "$ROOT/Models/Workshop/Ryobi Battery Holder V2/files/holder.stl"
touch "$ROOT/Models/Workshop/Drill Bit Organizer/files/organizer.3mf"
touch "$ROOT/Models/Gridfinity/Gridfinity Bin 2x2/files/bin.stl"
touch "$ROOT/Models/Electronics/Arduino Case/files/case.step"
touch "$ROOT/Models/Printer/Benchy Calibration/files/benchy.stl"
printf 'fake preview\n' > "$ROOT/Models/Workshop/Ryobi Battery Holder V2/preview.png"
echo "Created $ROOT"
