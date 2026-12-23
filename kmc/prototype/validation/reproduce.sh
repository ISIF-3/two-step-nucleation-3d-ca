#!/usr/bin/env bash
set -euo pipefail
py="${PYTHON:-python3}"
if [[ "$py" == */* && "$py" != /* ]]; then py="$PWD/$py"; fi
cd -- "$(dirname -- "$0")"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="${MPLCONFIGDIR:-$PWD/.build/mpl}"
if [[ $# -gt 1 || ( $# -eq 1 && "$1" != --simulate ) ]]; then
    echo "Usage: bash reproduce.sh [--simulate]" >&2
    exit 2
fi
"$py" -c 'import sys, numpy, matplotlib
if sys.version_info < (3, 11) or not __debug__:
    sys.exit("Use Python 3.11+ with assertions enabled.")'
if [[ $# == 0 ]]; then
    "$py" unpack.py
    "$py" test_adapter.py
else
    "$py" simulation.py volume 32 3
    "$py" simulation.py volume 48 3
    "$py" simulation.py fresh 2.5
    for name in fine06 fine25; do "$py" simulation.py "$name" 64 701 702 703; done
    for name in li2 li3 luong; do "$py" simulation.py "$name" 64; done
    "$py" test_adapter.py --simulate
    "$py" finish_reference.py
fi
"$py" analyze.py --all
"$py" figures.py
"$py" step_figure.py
"$py" history_check.py
"$py" fate.py
"$py" verify.py
