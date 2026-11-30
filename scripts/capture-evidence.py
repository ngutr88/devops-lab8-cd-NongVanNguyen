"""Capture real service pages and clearly labelled views of saved command output."""
import base64
import html
import json
import pathlib
import subprocess
import urllib.request
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parents[1]
shots = root / 'screenshots'
shots.mkdir(exist_ok=True)
secrets = json.loads(pathlib.Path('D:/Lab7-Devops/.private/services.json').read_text())
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1500, 'height': 1000}, device_scale_factor=1)
    def output_view(name, title, content):
        page.set_content('<html><meta charset="utf-8"><style>body{font:18px Consolas,monospace;padding:36px;background:#f5f7fa;color:#152638}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:15px}h1{font:30px Georgia}small{color:#546573}</style>'
            '<h1>' + html.escape(title) + '</h1><small>Lab 8 | Nong Van Nguyen | DTC235180138 | Saved execution output</small><pre>'
            + html.escape(content) + '</pre></html>')
        page.screenshot(path=str(shots / name), full_page=True)
    build = (root / 'evidence/01-docker-build.txt').read_text(encoding='utf-8-sig')
    output_view('01-docker-build.png', 'Docker multi-stage build', '\n'.join(build.splitlines()[-65:]))
    output_view('02-docker-images-size.png', 'Image size comparison',
        (root / 'evidence/02-image-sizes.txt').read_text(encoding='utf-8-sig') + '\n' +
        (root / 'evidence/02-image-bytes.txt').read_text(encoding='utf-8-sig'))
    output_view('03-compose-ps.png', 'Docker Compose: App / Redis / Nginx',
        (root / 'evidence/03-compose-ps.txt').read_text(encoding='utf-8-sig') + '\nRedis: ' +
        (root / 'evidence/03-redis-ping.txt').read_text(encoding='utf-8-sig'))
    page.goto('https://hub.docker.com/r/nguyen263/devops-lab8-app/tags', wait_until='networkidle', timeout=90000)
    page.screenshot(path=str(shots / '04-docker-hub.png'), full_page=True)
    page.goto('http://localhost:8080/login')
    page.get_by_label('Username').fill('admin')
    page.get_by_label('Password').fill(secrets['jenkinsPassword'])
    page.get_by_role('button', name='Sign in').click()
    page.wait_for_url('**/')
    page.goto('http://localhost:8080/job/DevOps-Lab8-CD-Pipeline/', wait_until='networkidle')
    page.screenshot(path=str(shots / '05-jenkins-cd-pipeline.png'), full_page=True)
    page.goto('http://localhost:8080/job/DevOps-Lab8-CD-Pipeline/lastSuccessfulBuild/console', wait_until='networkidle')
    page.screenshot(path=str(shots / '05b-jenkins-console.png'), full_page=True)
    page.goto('http://localhost:8080/job/DevOps-Lab8-CI-CD-Pipeline/', wait_until='networkidle')
    page.screenshot(path=str(shots / '08-ci-cd-bonus.png'), full_page=True)
    responses = {}
    for url in ['http://localhost:18080/', 'http://localhost:18080/health', 'http://localhost:3002/', 'http://localhost:3002/health']:
        responses[url] = json.load(urllib.request.urlopen(url))
    text = json.dumps(responses, indent=2)
    (root / 'evidence/06-verify-deploy.json').write_text(text)
    output_view('06-verify-deploy.png', 'HTTP verification: Nginx and CD production', text)
    page.set_content('''<meta charset="utf-8"><style>body{font:21px Georgia;padding:45px;color:#173349}table{border-collapse:collapse;width:100%}td,th{border:1px solid #aabac3;padding:22px;text-align:left}th{background:#e5eef1}h1{font-size:34px}</style>
    <h1>Lab 8 - CI vs CD</h1><p>Nong Van Nguyen - DTC235180138</p>
    <table><tr><th>Tieu chi</th><th>CI</th><th>CD</th></tr>
    <tr><td>Muc dich</td><td>Tich hop va kiem tra code</td><td>Phat hanh va trien khai</td></tr>
    <tr><td>Thao tac</td><td>Install, build, test</td><td>Build image, push, deploy, verify</td></tr>
    <tr><td>Dau ra</td><td>Artifact va ket qua test</td><td>Container chay va healthy</td></tr>
    <tr><td>Cong cu</td><td>Node.js test (Lab8), Maven (Lab7)</td><td>Docker, Docker Hub, Jenkins</td></tr>
    <tr><td>Khi that bai</td><td>Khong chuyen sang CD</td><td>Khong xac nhan phat hanh thanh cong</td></tr></table>''')
    page.screenshot(path=str(shots / '07-ci-vs-cd-table.png'), full_page=True)
    browser.close()
print('Evidence screenshots saved.')
