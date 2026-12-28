import subprocess,pathlib,time
sites={'Dublin':(53.35,-6.26),'London':(51.5,-.12),'Paris':(48.86,2.35),'Hamburg':(53.55,10),'Berlin':(52.52,13.4),'Warsaw':(52.23,21.01),'Prague':(50.08,14.44),'Vienna':(48.21,16.37),'Oslo':(59.91,10.75),'Stockholm':(59.33,18.07),'Helsinki':(60.17,24.94),'Madrid':(40.42,-3.7),'Rome':(41.9,12.5),'Bucharest':(44.43,26.1),'Budapest':(47.5,19.04),'sample':(52,5)}
for name,(lat,lon) in sites.items():
 if name not in ['Berlin','Paris','Stockholm','Dublin','sample'] or (pathlib.Path(name+'.json').exists() and pathlib.Path(name+'.json').stat().st_size>10000):continue
 url=f'https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date=1960-12-01&end_date=2025-12-31&daily=pressure_msl_mean,wind_speed_10m_mean,wind_direction_10m_dominant,shortwave_radiation_sum,sunshine_duration,soil_moisture_0_to_7cm_mean&models=era5'
 r=subprocess.run(['curl','-sSL','--max-time','90',url,'-o',name+'.json','-w','%{http_code}'],capture_output=True)
 print(name,r.stdout,flush=True)
 if r.stdout==b'429':break
 if name!="sample":time.sleep(62)
