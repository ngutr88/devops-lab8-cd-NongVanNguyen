"""Configure the Lab 8 job and isolated agent using existing local credentials."""
import base64
import http.cookiejar
import json
import pathlib
import subprocess
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
secrets = json.loads(pathlib.Path('D:/Lab7-Devops/.private/services.json').read_text())
docker_auth = json.loads(subprocess.check_output(
    ['docker-credential-desktop', 'get'], input=b'https://index.docker.io/v1/\n'))
assert docker_auth['Username'] == 'nguyen263'
git_auth = subprocess.run(['git', 'credential', 'fill'],
    input='protocol=https\nhost=github.com\n\n', text=True, capture_output=True, check=True).stdout
git_auth = dict(line.split('=', 1) for line in git_auth.splitlines() if '=' in line)

def github(path, payload=None):
    req = urllib.request.Request('https://api.github.com/' + path,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={'Authorization': 'Bearer ' + git_auth['password'],
                 'Accept': 'application/vnd.github+json', 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=60))

owner = github('user')['login']
repo_name = 'devops-lab8-cd-NongVanNguyen'
try:
    repo = github(f'repos/{owner}/{repo_name}')
except urllib.error.HTTPError as exc:
    if exc.code != 404:
        raise
    repo = github('user/repos', {'name': repo_name, 'private': True,
        'description': 'Lab 8 - Docker and Jenkins CD - Nong Van Nguyen DTC235180138'})
url = repo['clone_url']
subprocess.run(['git', 'init', '-b', 'main'], cwd=ROOT, check=True)
remotes = subprocess.check_output(['git', 'remote'], cwd=ROOT, text=True).split()
if 'origin' not in remotes:
    subprocess.run(['git', 'remote', 'add', 'origin', url], cwd=ROOT, check=True)
subprocess.run(['git', 'add', '.'], cwd=ROOT, check=True)
subprocess.run(['git', 'commit', '-m', 'Implement Lab 8 Docker and Jenkins CD pipeline'], cwd=ROOT, check=True)
subprocess.run(['git', 'push', '-u', 'origin', 'main'], cwd=ROOT, check=True)

opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
opener.addheaders = [('Authorization', 'Basic ' + base64.b64encode(
    ('admin:' + secrets['jenkinsPassword']).encode()).decode())]
base = 'http://localhost:8080/'
crumb = json.load(opener.open(base + 'crumbIssuer/api/json'))

def groovy(script):
    req = urllib.request.Request(base + 'scriptText',
        data=urllib.parse.urlencode({'script': script}).encode(),
        headers={crumb['crumbRequestField']: crumb['crumb']})
    return opener.open(req, timeout=120).read().decode()

result = groovy('''
import jenkins.model.Jenkins
import hudson.model.Node
import hudson.slaves.DumbSlave
import hudson.slaves.JNLPLauncher
import hudson.slaves.RetentionStrategy
import com.cloudbees.plugins.credentials.*
import com.cloudbees.plugins.credentials.domains.Domain
import com.cloudbees.plugins.credentials.impl.UsernamePasswordCredentialsImpl
import hudson.plugins.git.*
import org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob
def j = Jenkins.get()
if (j.getNode('lab8-docker') == null) {
    def n = new DumbSlave('lab8-docker', '/home/jenkins/agent', new JNLPLauncher(true))
    n.setNumExecutors(1)
    n.setLabelString('lab8-docker')
    n.setMode(Node.Mode.EXCLUSIVE)
    n.setRetentionStrategy(new RetentionStrategy.Always())
    j.addNode(n)
}
def store = SystemCredentialsProvider.getInstance().getStore()
def id = 'docker-hub-credentials_1'
if (!store.getCredentials(Domain.global()).any { it.id == id }) {
    store.addCredentials(Domain.global(), new UsernamePasswordCredentialsImpl(
        CredentialsScope.GLOBAL, id, 'Docker Hub Lab8', ''' + json.dumps(docker_auth['Username']) + ', ' + json.dumps(docker_auth['Secret']) + '''))
}
def job = j.getItem('DevOps-Lab8-CD-Pipeline')
if (job == null) job = j.createProject(WorkflowJob, 'DevOps-Lab8-CD-Pipeline')
def scm = new GitSCM([new UserRemoteConfig(''' + json.dumps(url) + ''', null, null, 'github-credentials')],
    [new BranchSpec('*/main')], false, [], null, null, [])
job.setDefinition(new CpsScmFlowDefinition(scm, 'Jenkinsfile'))
job.save()
j.save()
println('LAB8_CONFIGURED')
''')
if 'LAB8_CONFIGURED' not in result:
    raise RuntimeError('Jenkins configuration failed; inspect Jenkins logs locally.')
agent_secret = groovy("print(Jenkins.get().getComputer('lab8-docker').getJnlpMac())").strip()
private = ROOT / '.private'
private.mkdir(exist_ok=True)
(private / 'agent.env').write_text('JENKINS_URL=http://host.docker.internal:8080/\n'
    'JENKINS_AGENT_NAME=lab8-docker\nJENKINS_WEB_SOCKET=true\nJENKINS_SECRET=' + agent_secret + '\n')
print('Repository: ' + url)
print('Jenkins job and agent configured. Secrets kept out of output and Git.')
