$ErrorActionPreference = 'Stop'
Set-Location "$PSScriptRoot/.."
New-Item -ItemType Directory -Force build | Out-Null
function Invoke-Step { & $args[0] @($args[1..($args.Length - 1)])
    if ($LASTEXITCODE -ne 0) { throw "Failed: $args" } }
Invoke-Step javac -encoding UTF-8 -d build src/Workshop.java src/Batch.java src/Motion.java tests/Checks.java tests/Audit.java scripts/Replay.java
Invoke-Step java -cp build Checks
Invoke-Step java -cp build Audit
Invoke-Step java -cp build Batch results_regenerated
Invoke-Step python scripts/check_sources.py
Invoke-Step python scripts/analyze.py results_regenerated
Invoke-Step python scripts/analyze.py results
Get-ChildItem results_regenerated -Recurse -File | ForEach-Object {
    $reference = $_.FullName.Replace('results_regenerated','results')
    if ((Get-FileHash $_.FullName).Hash -ne (Get-FileHash $reference).Hash) { throw "Mismatch: $reference" }
}
