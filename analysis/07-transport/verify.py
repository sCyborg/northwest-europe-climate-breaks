from trajectories import *
def check():
 u=np.zeros((13,94,192),np.float32)
 with nc.Dataset('u1961.nc') as ds:lat=np.ascontiguousarray(ds['lat'][:],np.float32)
 mon=np.zeros(13,np.int32)
 p=np.array([[3.,56.],[12.,51.]])
 a,w=go(u,u,lat,p,mon,4)
 assert a[0,0,2,1]==48 and a[0,1,2,4]==48
 assert np.allclose(w[0,:,-1],p)
 a,w=go(u+5,u,lat,p,mon,4)
 expected=p[:,0]-5*72*3600/111195.08/np.cos(np.deg2rad(p[:,1]))
 assert np.allclose(w[0,:,-1,0],expected,atol=.00001)
 a,w=go(u,u+5,lat,p,mon,4)
 assert np.allclose(w[0,:,-1,1],p[:,1]-5*72*3600/111195.08)
 print('Stationary and uniform wind tests passed')
def compare():
 for y in (1961,1988,1999,2014,2025):
  if not Path(f'calc/{y}-8.npz').exists():process(y,8)
  a,b=[np.load(f'calc/{y}-{k}.npz')['sums'].sum(0)[:,2] for k in [4,8]]
  print(y,'absolute percentage point difference mean and max',np.mean(abs(a[:,0]/a[:,9]-b[:,0]/b[:,9]))*100,np.max(abs(a[:,0]/a[:,9]-b[:,0]/b[:,9]))*100)
if __name__=='__main__':check();compare()
