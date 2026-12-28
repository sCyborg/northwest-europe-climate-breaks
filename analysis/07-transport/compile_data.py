from analyze import *
def read(y,k=8):return np.load(f'calc/{y}-{k}.npz')
def compile_data():
 Z=np.concatenate([read(y)['sums'] for y in range(1960,2026)])
 total=days.sum()*4*162
 bad=sum(int(read(y)['invalid']) for y in range(1960,2026))
 assert (Z[:,:,:,9].sum((0,1))==total-bad).all()
 print('attempted, excluded',total,bad)
 for i,h in enumerate([24,48,72]):
  t=Z[:,:,i].sum((0,1))
  print(h,'coverage',t[8]/(t[9]*h-t[4]),'mean NS hours per contact',t[1]/t[0])
 assert (np.diff(Z[:,:,:,0],axis=2)>=0).all() and (np.diff(Z[:,:,:,1],axis=2)>=0).all()
 np.save('monthly',Z)
if __name__=='__main__':compile_data()
