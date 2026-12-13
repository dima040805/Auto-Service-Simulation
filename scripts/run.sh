#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p build
javac -encoding UTF-8 -d build src/*.java tests/*.java scripts/Replay.java
java -cp build Checks
java -cp build Audit
java -cp build Batch results_regenerated
python3 scripts/check_sources.py
python3 scripts/analyze.py results_regenerated
python3 scripts/analyze.py results
diff -qr -x native results results_regenerated
