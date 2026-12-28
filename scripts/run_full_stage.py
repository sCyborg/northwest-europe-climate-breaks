"""Optional full calculation from already authorized, fetched and staged raw cache."""
import argparse, os, platform, subprocess, sys
from pathlib import Path
from prepare_full import copy_once
ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'.cache'/'raw'
PLAN={
 'knmi':(['scan.py'],[]),
 'eurobreaks':(['extract.py','analyze.py'],[]),
 'physics':(['temps.py','prepare.py','scan.py'],[]),
 'residuals':(['extend.py','model.py'],[('physics','physics-monthly.csv'),('physics','temperatures.csv')]),
 'structural':(['analysis.py'],[('residuals','features.csv'),('residuals','predictions.csv')]),
 'maritime':(['geography.py','run.py'],[('eurobreaks','stations.csv'),('physics','temperatures.csv'),('residuals','features.csv')]),
 'transport':(['masks.py','verify.py','trajectories.py','fine.py','compile_data.py','analyze.py','transfer.py','summarize.py','alignment.py','atlas.py','paths.py',['windcheck.py','1961','1988','1999','2014','2025'],'validate.py'],[('maritime','stations.csv'),('maritime','geo.csv'),('maritime','land.json'),('physics','temperatures.csv'),('residuals','features.csv')]),
 'origins':(['verify.py',['process.py','wait'],'resolution.py','aggregate.py','analyze.py','mixture.py','fixed.py','maps.py','report.py','explorer.py','trend.py'],[('maritime','stations.csv'),('maritime','geo.csv'),('physics','temperatures.csv'),('residuals','features.csv'),('transport','mask.npy')])
}
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('stage',choices=list(PLAN))
 a.add_argument('--run',action='store_true',help='Actually run selected stage, requires staged raw inputs and completed predecessors; default offline dry plan.')
 a.add_argument('--timeout-seconds',type=int,default=14400,help='Per command timeout, default four hours.')
 args=a.parse_args()
 commands,inputs=PLAN[args.stage];folder=CACHE/args.stage
 print('Stage',args.stage,'input handoffs',inputs,'commands',commands)
 if not args.run:return
 if not folder.is_dir():raise SystemExit('Run prepare_full.py with explicit staged cache first.')
 for predecessor,name in inputs:copy_once(CACHE/predecessor/name,folder/name)
 env=os.environ.copy();env['OPENBLAS_NUM_THREADS']='1';env['OMP_NUM_THREADS']='1';env['MKL_NUM_THREADS']='1';env['PYTHONDONTWRITEBYTECODE']='1'
 mpl=ROOT/'.cache'/'full-mpl';mpl.mkdir(parents=True,exist_ok=True);env['MPLCONFIGDIR']=str(mpl)
 if args.stage in ('transport','origins'):
  n='follow' if args.stage=='transport' else 'trace'
  system=platform.system();name=n+'.dll' if system=='Windows' else 'lib'+n+('.dylib' if system=='Darwin' else '.so')
  binary=ROOT/'.cache'/'native'/name
  if not binary.is_file():raise SystemExit('Compile native solver first.')
  env['CLIMATE_NATIVE_LIBRARY']=str(binary)
 # Prevent the original wait loops from masking missing annual data.
 if args.stage=='transport':
  expected=[folder/f'{c}{y}.nc' for y in range(1960,2026) for c in 'uv']
 elif args.stage=='origins':
  expected=[folder/f'{prefix}{v}.{y}.nc' for prefix,ys in [('',range(1960,2026)),('six.',[1961,1988,1999,2014,2025])] for y in ys for v in ['uwnd','vwnd','omega','air','pres.sfc']]
 else:expected=[]
 if any(not p.is_file() for p in expected):raise SystemExit('Missing annual raw files; refuse waiting loops.')
 for cmd in commands:
  args2=[cmd] if isinstance(cmd,str) else cmd
  # The numerical code remains unchanged; bounded wrapper controls process lifetime.
  subprocess.run([sys.executable,*args2],cwd=folder,env=env,check=True,timeout=args.timeout_seconds)
 print('Selected full stage completed. Compare exact outputs to replay_manifest.json; this is not automatically certified as the original snapshot.')
if __name__=='__main__':main()
