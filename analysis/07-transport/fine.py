from trajectories import *
missing=set(range(1960,2026))
while missing:
 for year in sorted(missing):
  if Path(f'calc/{year}-8.npz').exists():missing.remove(year)
  elif all(Path(c+str(y)+'.nc').exists() for y in [max(year-1,1960),year] for c in 'uv'):
   process(year,8);missing.remove(year)
 if missing:time.sleep(5)
