"""Stage explicit source files in an already-downloaded ignored raw cache; no fetch."""
import argparse, hashlib, json, shutil, tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PHASES=dict(zip(['01-knmi','02-eurobreaks','03-physics','04-residuals','05-structural','06-maritime','07-transport','08-origins'],['knmi','eurobreaks','physics','residuals','structural','maritime','transport','origins']))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def copy_once(src,dst):
 if not src.is_file():raise RuntimeError('missing input: '+src.name)
 if dst.exists():
  if sha(src)==sha(dst):return
  raise RuntimeError('refuse to overwrite changed file: '+dst.name)
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--stage-cache',action='store_true',help='Actually stage and unpack allowed source inputs. Default dry plan.')
 a.add_argument('--allow-size-only',action='store_true',help='Acknowledge historical bulk exact SHA is unavailable.')
 args=a.parse_args()
 cache=ROOT/'.cache'/'raw'
 print('Full regeneration expects existing ignored cache:',cache.relative_to(ROOT))
 print('Stages:',', '.join(PHASES.values()))
 if not args.stage_cache:return
 m=json.loads((ROOT/'data_sources.json').read_text(encoding='utf8'))
 if any(r.get('historical_identity_status')=='disputed' for r in m['files']):raise SystemExit('Historical raw-stage preparation refused: disputed source byte identities; see docs/raw-provenance-discrepancies.md.')
 if not args.allow_size_only and any(not r['sha256'] for r in m['files']):raise SystemExit('Explicit size-only acknowledgement needed for unpinned historical bulk inputs, or update exact source lock first.')
 for r in m['files']:
  p=cache/r['relative_cache_path']
  if not p.is_file() or p.is_symlink() or p.stat().st_size!=r['bytes'] or r['sha256'] and sha(p)!=r['sha256']:raise RuntimeError('missing or changed locked input: '+r['relative_cache_path'])
 for phase,folder in PHASES.items():
  target=cache/folder;target.mkdir(exist_ok=True)
  for p in (ROOT/'analysis'/phase).iterdir():
   if p.is_file():copy_once(p,target/p.name)
 # Only the four exact expected GHCN members are extracted; no archive traversal.
 for n,q in [('adjusted','qcf'),('unadjusted','qcu')]:
  with tarfile.open(cache/'eurobreaks'/(n+'.tar.gz'),'r:gz') as archive:
   prefix='ghcnm.v4.0.1.20261227/'
   expected={prefix+f'ghcnm.tavg.v4.0.1.20261227.{q}.{ext}' for ext in ('dat','inv')}
   members={m.name.removeprefix('./'):m for m in archive.getmembers() if m.isfile()}
   if set(members)!=expected:raise RuntimeError('unexpected GHCN archive member set')
   for path,member in members.items():
    dst=cache/'eurobreaks'/path;dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists():raise RuntimeError('refuse existing extracted file; use a clean ignored raw cache')
    with archive.extractfile(member) as inp,dst.open('xb') as out:shutil.copyfileobj(inp,out)
 copy_once(cache/'tg_hom_mnd260.txt',cache/'knmi'/'tg_hom_mnd260.txt')
 copy_once(cache/'eurobreaks'/'etmgeg_260.zip',cache/'knmi'/'etmgeg_260.zip')
 copy_once(cache/'maritime'/'ne_10m_geography_marine_polys.zip',cache/'transport'/'ne_10m_geography_marine_polys.zip')
 copy_once(cache/'maritime'/'ne_50m_admin_0_countries.zip',cache/'origins'/'ne_50m_admin_0_countries.zip')
 copy_once(cache/'eurobreaks'/'ghcnm.v4.0.1.20261227'/'ghcnm.tavg.v4.0.1.20261227.qcf.inv',cache/'maritime'/'inventory.txt')
 print('Prepared exact cache layout, no bulk copies; now follow stage commands in docs/reproduce.md.')
if __name__=='__main__':main()
