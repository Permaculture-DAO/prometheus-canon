"""Verify exact candidate payload inventory and hashes; no signature claim."""
from pathlib import Path
import hashlib
import sys
root=Path(__file__).resolve().parent
expected={}
for line in (root/'SHA256SUMS.txt').read_text().splitlines():
    digest,name=line.split('  ',1)
    path=Path(name)
    if path.is_absolute() or '..' in path.parts or name in expected:
        raise SystemExit('invalid manifest path')
    expected[name]=digest
actual={str(p.relative_to(root)):p for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='SHA256SUMS.txt'}
if actual.keys()!=expected.keys(): raise SystemExit('candidate inventory mismatch')
for name,p in actual.items():
    if hashlib.sha256(p.read_bytes()).hexdigest()!=expected[name]: raise SystemExit(f'hash mismatch: {name}')
print(f'Candidate inventory and SHA256 verified: {len(actual)} files. Not a signature or admission.')
