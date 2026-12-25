#!/bin/sh
set -e
cd "$(dirname "$0")/../electrical"
mkdir -p out
if command -v kicad-cli >/dev/null 2>&1; then
  run() { (cd kicad && "$@"); }
else
  run() { docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w -w /w/kicad kicad/kicad:10.0 "$@"; }
fi
case "${1:-schematic}" in
schematic)
  run kicad-cli sch erc --format json --severity-all --exit-code-violations -o ../out/erc.json hub.kicad_sch
  run kicad-cli sch export netlist --format kicadxml -o ../out/netlist.xml hub.kicad_sch
  run kicad-cli sch export pdf -o ../out/schematic.pdf hub.kicad_sch
  ;;
*)
  echo "usage: $0 schematic" >&2
  exit 2
  ;;
esac
