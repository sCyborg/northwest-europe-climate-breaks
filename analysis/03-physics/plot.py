import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axes=plt.subplots(4,1,figsize=(11,9),sharex=True)
fig.subplots_adjust(left=.085,right=.97,top=.845,bottom=.108,hspace=.55)
fig.text(.065,.935,'The physical records behind the temperature stripes',size=20,weight='bold',color='#173545')
fig.text(.065,.892,'1961–2025    /    Annual or seasonal observations in grey    /    Fitted levels in colour',size=12,color='#426072')
for ax,(k,s,label,col) in zip(axes,[
 ('uwnd NW Europe','Winter','Winter  /  NW European eastward wind at 10 m  (m/s)','#087979'),
 ('sst North Sea','Autumn','Autumn  /  North Sea surface temperature  (°C)','#087979'),
 ('soilw Europe','Summer','Summer  /  European land soil water  (mm, modelled)','#b45321'),
 ('dswrf Europe','Summer','Summer  /  Incoming solar radiation across the European box  (W/m²)','#b45321')]):
 y=np.array(next(r[2:] for r in values if r[0]==k and r[1]==s));t=np.arange(1961,2026)
 cuts=main[k,s]
 a=np.split(y,[i-1961 for i in cuts])
 ax.plot(t,y,'o-',color='#93a7b5',ms=3,lw=1)
 ax.step(t,np.concatenate([np.full_like(z,z.mean()) for z in a]),where='mid',color=col,lw=2.7)
 for i in cuts:
  ax.axvline(i-.5,color=col,ls=':',alpha=.7)
  ax.text(i-.5,.96,str(i),transform=ax.get_xaxis_transform(),ha='center',va='top',color=col,weight='bold',bbox=dict(facecolor='white',edgecolor='none',pad=1))
 ax.set_xlim(1960,2026);ax.margins(y=.16)
 ax.set_title(label,loc='left',size=12,weight='bold',color='#173545')
 ax.spines[:].set_visible(False);ax.grid(axis='y',alpha=.21);ax.tick_params(length=0,pad=6,colors='#405465')
fig.text(.065,.035,'NOAA PSL  /  NCEP–NCAR Reanalysis 1, ERSSTv5 and CPC soil moisture   •   Minimum segment of 10 years',size=10,color='#426072')
fig.savefig('physics.png',dpi=150)
