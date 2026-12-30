$ErrorActionPreference = "Stop"
Write-Host "Running Clause2Code one-command readiness audit demo..."
python -m clause2code demo --policies policies --repo sample_fintech --output-dir outputs
Write-Host "Open outputs/report.html and outputs/blackboard_graph.html in your browser."
