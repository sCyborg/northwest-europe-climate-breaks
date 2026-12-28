"""Explicit, fail-closed data acquisition. No network is used by default."""
import argparse, hashlib, json, os, shutil, sys, tempfile, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def checked(path,r,allow_size_only=False):
 if not path.is_file() or path.is_symlink() or path.stat().st_size!=r['bytes']:return False
 return sha(path)==r['sha256'] if r['sha256'] else allow_size_only
def safe_relative(s):
 p=Path(s)
 if p.is_absolute() or '..' in p.parts:raise ValueError('unsafe manifest path')
 return p
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--dataset',action='append',default=[],help='Exact dataset name, repeated; default selects all.')
 a.add_argument('--include-bulk',action='store_true',help='Include 54.6GB bulk records in plan or explicit fetch.')
 a.add_argument('--fetch',action='store_true',help='Actually retrieve selected public sources; default is offline plan.')
 a.add_argument('--ack-open-meteo-api-terms',action='store_true',help='Confirm current hosted Open-Meteo service terms, distinct from data CC BY 4.0. Free hosted API is noncommercial and rate limited.')
 a.add_argument('--allow-size-only',action='store_true',help='Explicitly accept size-only verification for historical bulk files whose SHA was not preserved. Not exact version proof.')
 a.add_argument('--verify-local',type=Path,help='Read-only compare existing source layout, no network.')
 a.add_argument('--hash-all',action='store_true',help='When verifying local, hash unpinned bulk files and print JSON records. Expensive read only.')
 args=a.parse_args()
 manifest=json.loads((ROOT/'data_sources.json').read_text(encoding='utf8'))
 records=[r for r in manifest['files'] if (not args.dataset or r['dataset'] in args.dataset) and (args.include_bulk or not r['bulk'])]
 if not records:raise SystemExit('No matching records; check exact dataset names.')
 print(f'{len(records)} records, {sum(r["bytes"] for r in records):,} bytes; bulk={args.include_bulk}')
 disputed=[r for r in records if r.get('historical_identity_status')=='disputed']
 if disputed:
  print('Disputed historical byte identity:',len(disputed))
  for r in disputed:print('DISPUTED',r['relative_cache_path'],r['sha256'],r['later_observed_sha256'])
  if args.verify_local or args.fetch:raise SystemExit('Exact historical acquisition/verification refused for disputed source records; see docs/raw-provenance-discrepancies.md.')
 if args.verify_local:
  errors=[];unknown=[]
  for r in records:
   p=args.verify_local/safe_relative(r['relative_cache_path'])
   if not p.is_file() or p.is_symlink() or p.stat().st_size!=r['bytes']:errors.append(r['relative_cache_path']);continue
   if r['sha256'] and sha(p)!=r['sha256']:errors.append(r['relative_cache_path'])
   elif not r['sha256']:
    unknown.append(r['relative_cache_path'])
    if args.hash_all:print(json.dumps({'path':r['relative_cache_path'],'actual_sha256':sha(p)}))
  print(f'missing/mismatch={len(errors)}, size-only-unpinned={len(unknown)}')
  for err in errors:print('MISMATCH',err)
  if errors:raise SystemExit(1)
  if unknown and not(args.allow_size_only or args.hash_all):raise SystemExit('Unpinned inputs deliberately not certified; use --allow-size-only or --hash-all.')
  return
 for r in records:
  print(r['relative_cache_path'],r['bytes'],r['sha256'] or 'SHA unavailable',r['url'])
 if not args.fetch:return
 if any(r['dataset'].startswith('Open-Meteo') for r in records) and not args.ack_open_meteo_api_terms:raise SystemExit('Open-Meteo hosted service terms require explicit acknowledgement; no download started.')
 if any(not r['sha256'] for r in records) and not args.allow_size_only:raise SystemExit('Unpinned inputs require explicit --allow-size-only; no download started.')
 cache=ROOT/'.cache'/'raw'
 cache.mkdir(parents=True,exist_ok=True)
 for r in records:
  dest=cache/safe_relative(r['relative_cache_path'])
  dest.parent.mkdir(parents=True,exist_ok=True)
  if dest.exists():
   if checked(dest,r,args.allow_size_only):print('verified cached',r['relative_cache_path']);continue
   raise SystemExit('Refuse to replace mismatched existing file: '+r['relative_cache_path'])
  if not r['url'].startswith('https://'):raise ValueError('HTTPS only')
  fd,tmp=tempfile.mkstemp(prefix=dest.name+'.',suffix='.partial',dir=dest.parent)
  os.close(fd);tmp=Path(tmp)
  try:
   with urllib.request.urlopen(r['url'],timeout=120) as response,tmp.open('wb') as out:
    if not response.geturl().startswith('https://'):raise ValueError('HTTPS redirect required')
    h=hashlib.sha256();size=0
    while True:
     data=response.read(1024*1024)
     if not data:break
     size+=len(data)
     if size>r['bytes']:raise ValueError('remote object size changed')
     h.update(data);out.write(data)
   if size!=r['bytes'] or r['sha256'] and h.hexdigest()!=r['sha256']:raise ValueError('snapshot mismatch; mutable upstream is not identical')
   if dest.exists():raise FileExistsError(dest)
   tmp.rename(dest)
   print('cached',r['relative_cache_path'],h.hexdigest(),'PIN VERIFIED' if r['sha256'] else 'SIZE ONLY; NOT original verified')
  except Exception:
   # Preserve only this newly staged, mismatched partial in ignored cache for
   # investigation; never silently replace it or the original data.
   print('incomplete or changed source retained at ignored partial cache:',tmp.name,file=sys.stderr)
   raise
if __name__=='__main__':main()
