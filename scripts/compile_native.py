"""Compile the two reviewed C numerical solvers locally; binaries stay ignored."""
import argparse, os, platform, shutil, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--solver',choices=['follow','trace','both'],default='both')
 a.add_argument('--cc',default=os.environ.get('CC','clang'))
 args=a.parse_args()
 cc=shutil.which(args.cc)
 if not cc:raise SystemExit('Install a compatible C compiler or pass --cc.')
 out=ROOT/'.cache'/'native';out.mkdir(parents=True,exist_ok=True)
 system=platform.system()
 for name,phase in [('follow','07-transport'),('trace','08-origins')]:
  if args.solver not in (name,'both'):continue
  source=ROOT/'analysis'/phase/(name+'.c')
  if system=='Windows': flags=['-O3','-shared'];target=out/(name+'.dll')
  elif system=='Darwin': flags=['-O3','-dynamiclib','-fPIC'];target=out/('lib'+name+'.dylib')
  else: flags=['-O3','-shared','-fPIC'];target=out/('lib'+name+'.so')
  if target.exists():raise SystemExit('Refuse to replace previously compiled binary; preserve it or use a clean checkout cache.')
  subprocess.run([cc,*flags,str(source),'-o',str(target)]+([] if system=='Windows' else ['-lm']),check=True)
  print(name,target.name,target.stat().st_size)
if __name__=='__main__':main()
