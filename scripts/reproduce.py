"""Verify retained outputs or reproduce eight stages from exact local frozen inputs."""
import argparse, csv, hashlib, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def safe(s):
 p=Path(s)
 if p.is_absolute() or '..' in p.parts:raise ValueError('unsafe path')
 return p
def verify_one(path,expected):
 return path.is_file() and not path.is_symlink() and path.stat().st_size==expected['bytes'] and sha(path)==expected['sha256']
def validate_saved():
 manifest=json.loads((ROOT/'docs'/'result_manifest.json').read_text(encoding='utf8'))
 checks=[(ROOT/safe(r['path']),r) for r in manifest['files']]
 web=json.loads((ROOT/'web-data'/'manifest.json').read_text(encoding='utf8'))
 checks.extend((ROOT/'web-data'/safe(r['path']),r) for r in web['tables'].values())
 for series in web['station_series'].values():checks.extend((ROOT/'web-data'/safe(r['path']),r) for r in series['files'].values())
 bad=[str(p.relative_to(ROOT)) for p,r in checks if not verify_one(p,r)]
 print('saved outputs and browser payload hashes:',len(checks)-len(bad),'/',len(checks))
 if bad:
  print('MISMATCH',*bad,sep='\n');return False
 return True
def run_stage(id,s,source,workroot,timeout):
 d=workroot/id;d.mkdir()
 # Copy explicit source and frozen inputs only. Never copy a source tree or raw globals.
 for p in (ROOT/'analysis'/id).iterdir():
  if p.is_file():shutil.copyfile(p,d/p.name)
 for r in s['inputs']:
  origin=source/safe(r['source']);target=d/safe(r['target'])
  if not verify_one(origin,r):raise RuntimeError('missing or changed frozen input: '+r['source'])
  target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():raise RuntimeError('input overlaps source file: '+r['target'])
  shutil.copyfile(origin,target)
 # Guard child Python processes against outbound network requests. These
 # frozen stages require none. No credentials or external data are used.
 guard=workroot/'offline_guard';guard.mkdir(exist_ok=True)
 (guard/'sitecustomize.py').write_text('''import sys
def deny(event, args):
    if event in ("socket.connect","socket.bind","socket.getaddrinfo","socket.gethostbyname","socket.gethostbyaddr"):
        raise RuntimeError("Frozen replay forbids network: "+event)
sys.addaudithook(deny)
''',encoding='utf8')
 mpl=workroot/'mpl';mpl.mkdir(exist_ok=True)
 env=os.environ.copy();env['PYTHONPATH']=str(guard)+os.pathsep+env.get('PYTHONPATH','')
 env['PYTHONDONTWRITEBYTECODE']='1';env['OPENBLAS_NUM_THREADS']='1';env['OMP_NUM_THREADS']='1';env['MKL_NUM_THREADS']='1';env['MPLCONFIGDIR']=str(mpl)
 results=[]
 for i,cmd in enumerate(s['commands'],1):
  t=time.monotonic()
  with (d/f'replay-{i}.log').open('wb') as log:
   try:
    run=subprocess.run([sys.executable,*cmd],cwd=d,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=timeout,check=False)
    returncode=run.returncode
   except subprocess.TimeoutExpired:returncode=124
  results.append({'command':cmd,'exit_code':returncode,'elapsed_seconds':round(time.monotonic()-t,3)})
  print(id,cmd[0],'exit',returncode,flush=True)
  if returncode:break
 checks=[]
 for r in s['expected']:
  p=d/safe(r['target'])
  checks.append({'file':r['target'],'exact':verify_one(p,r),'actual_sha256':sha(p) if p.is_file() else None,'expected_sha256':r['sha256']})
 return {'stage':id,'commands':results,'checks':checks,'exact':len(results)==len(s['commands']) and all(r['exit_code']==0 for r in results) and all(r['exact'] for r in checks)}
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--stage',action='append',default=[],help='Exact stage IDs, repeat or all; default verifies saved results without rerunning.')
 a.add_argument('--source-root',type=Path,help='Existing exact frozen input layout; reads/copies only allowlisted inputs into ignored replay work directory.')
 a.add_argument('--timeout-seconds',type=int,default=300)
 args=a.parse_args()
 if not validate_saved():raise SystemExit(1)
 if not args.stage:return
 if not args.source_root or not args.source_root.is_dir():raise SystemExit('Existing frozen source layout required; see docs/reproduce.md.')
 spec=json.loads((ROOT/'docs'/'replay_manifest.json').read_text(encoding='utf8'))['stages']
 chosen=list(spec) if args.stage==['all'] else args.stage
 if any(k not in spec for k in chosen):raise SystemExit('Unknown stage; choose '+', '.join(spec))
 wd=ROOT/'.cache'/'replay';wd.mkdir(parents=True,exist_ok=True)
 work=Path(tempfile.mkdtemp(prefix='replay-',dir=wd));print('local ignored replay ID',work.name,flush=True)
 reports=[]
 for k in chosen:
  try:reports.append(run_stage(k,spec[k],args.source_root,work,args.timeout_seconds))
  except (OSError,ValueError,RuntimeError) as e:
   reports.append({'stage':k,'exact':False,'error':str(e)})
  print('stage',k,'exact',reports[-1]['exact'],flush=True)
 (work/'receipt.json').write_text(json.dumps({'mode':'frozen-derived replay','reports':reports},indent=2)+'\n',encoding='utf8')
 if not all(r['exact'] for r in reports):raise SystemExit(1)
if __name__=='__main__':main()
