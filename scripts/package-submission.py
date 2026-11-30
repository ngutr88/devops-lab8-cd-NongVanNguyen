"""Package only reviewed source, documentation and evidence; exclude credentials."""
import pathlib
import zipfile

root = pathlib.Path(__file__).resolve().parents[1]
target = root / 'Lab8_NongVanNguyen_DTC235180138.zip'
files = ['Dockerfile', 'Dockerfile.fat', 'Dockerfile.jenkins-agent', 'docker-compose.yml',
         'nginx.conf', 'Jenkinsfile', 'Jenkinsfile.ci-cd', '.dockerignore', '.gitignore',
         '.gitattributes', 'ho_ten_mssv.txt', 'README.md', 'BAO_CAO_LAB8.md', 'Lab8_HuongDan.md']
with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
    for name in files:
        archive.write(root / name, name)
    for folder in ['app', 'scripts', 'evidence', 'screenshots']:
        for path in sorted((root / folder).rglob('*')):
            if path.is_file() and not {'node_modules', '__pycache__', '.private'}.intersection(path.parts):
                archive.write(path, path.relative_to(root))
with zipfile.ZipFile(target) as archive:
    assert archive.testzip() is None
    assert not any('.private/' in p or 'node_modules/' in p for p in archive.namelist())
    print(f'{target.name}: {len(archive.namelist())} files, {target.stat().st_size} bytes; ZIP verified.')
