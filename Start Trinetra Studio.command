#!/bin/bash
# Double-click this file on a Mac to open Trinetra Studio.
cd "$(dirname "$0")"
if [ -f ".venv/bin/activate" ]; then source .venv/bin/activate; fi
echo ""
echo "  Starting Trinetra Studio..."
python3 -m trinetra.cli studio
