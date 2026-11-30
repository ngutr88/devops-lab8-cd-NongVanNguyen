$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (!(Test-Path .private/agent.env)) { throw 'Run setup-jenkins.py first.' }
# The Docker Desktop socket belongs to root; supplemental group grants access.
docker run -d --name lab8-jenkins-agent --group-add 0 `
    --env-file .private/agent.env `
    -v /var/run/docker.sock:/var/run/docker.sock `
    -v lab8-agent-work:/home/jenkins/agent `
    lab8-jenkins-agent:local
if ($LASTEXITCODE -ne 0) { throw 'Agent startup failed.' }
