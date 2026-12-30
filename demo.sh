#!/usr/bin/env bash
set -euo pipefail
echo "Running Clause2Code one-command readiness audit demo..."
python3 -m clause2code demo --policies policies --repo sample_fintech --output-dir outputs
echo "Open outputs/report.html and outputs/blackboard_graph.html in your browser."
