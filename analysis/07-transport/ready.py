from trajectories import *
for year in range(1975,2026):
 if all(Path(c+str(y)+'.nc').exists() for y in [year-1,year] for c in 'uv') and not Path(f'calc/{year}-4.npz').exists():process(year)
