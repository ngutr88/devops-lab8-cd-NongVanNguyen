$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
docker compose down
if ($LASTEXITCODE -ne 0) { throw 'Compose cleanup failed.' }
foreach ($name in @('lab8-cd-production', 'lab8-test-pull', 'lab8-jenkins-agent')) {
    $existing = docker ps -a --filter "name=^/$name`$" --format '{{.Names}}'
    if ($existing -eq $name) {
        docker stop $name
        docker rm $name
        if ($LASTEXITCODE -ne 0) { throw "Cannot remove $name" }
    }
}
docker ps --filter 'name=lab8' --format 'table {{.Names}}\t{{.Status}}'
