import sys
import numpy as np
from netCDF4 import Dataset as ncdf

# Module that performs the conversion
def convertgcm(filein1 = '/gpfs/data/fs71386/a11810641/data/amip_2d_example.nc', filein2 ='/gpfs/data/fs71386/a11810641/data/amip_3d_example.nc' , fileout = 'icon_vapor_psg.txt', itime=0):
	# Read ICON outputs across three different netCDF files

	nfile = ncdf(filein1)
	nfile2 = ncdf(filein2)
	uk = np.array((nfile2.variables['ua'])[0,::-1])
	vk = np.array((nfile2.variables['va'])[0,::-1])
	lat = (nfile.variables['lat'])[:]
	lon = (nfile.variables['lon'])[:]
	tmp = np.array((nfile2.variables['ta'])[0,::-1]) # temperature in K (in level)
	tmp = np.where((tmp>100) & (np.isfinite(tmp)), tmp, 300.0)
	#h2o = np.array((nfile2.variables['hus'])[0,::-1]) # specific humidity in kg/kg
	#h2o = np.where((h2o>0) & (np.isfinite(h2o)), h2o, 1e-30)
	#h2o = h2o/(1.0-h2o); h2o = h2o*(28.0/18.0) # Water vapor abundance [molecules/molecule]
	#Water = np.array((nfile2.variables['clw'])[0,::-1])  # Liquid water clouds in kg/kg
	#Water = np.where((Water>0) & (np.isfinite(Water)), Water, 1e-30)
	#WaterIce = np.array((nfile2.variables['cli'])[0,::-1]) # Water ice clouds in kg/kg
	#WaterIce = np.where((WaterIce>0) & (np.isfinite(WaterIce)), WaterIce, 1e-30)
	albedo = np.array((nfile.variables['albedo'])[0,:])*1e-2; # Ground albedo [0 to 1.0]
	albedo = np.where((albedo>=0) & (albedo<=1.0) & (np.isfinite(albedo)), albedo, 0.3)
	tsurf = np.array((nfile.variables['ts'])[0,:])  # Ground temperature [K]
	tsurf = np.where((tsurf>100) & (np.isfinite(tsurf)), tsurf, 288.0)
	#layer = np.array((nfile2.variables['height'])[:])
	sz = np.shape(tmp)
	press3D = np.array((nfile2.variables['pfull'])[0,::-1])*1e-5  


	# Save object parameters
	newf = []
	diameter = 12742.0
	gravity  = 9.81
	distance = 5
	semiaxis = 1
	period = 365
	ttransit = 46858
	phase = 180 
	stype = 'G'
	stemp = 5777
	sradius = 1
	ntransits = 1.0
	newf.append('<OBJECT>Planet')
	newf.append('<OBJECT-NAME>Earth')
	#newf.append('<OBJECT-DATE>2017/09/14 15:10')
	newf.append('<OBJECT-DIAMETER>12742')
	newf.append('<OBJECT-GRAVITY>%.2f' % gravity)
	newf.append('<OBJECT-GRAVITY-UNIT>g')
	newf.append('<OBJECT-STAR-DISTANCE>1.0058')
	newf.append('<OBJECT-STAR-VELOCITY>0.0')
	newf.append('<OBJECT-SOLAR-LONGITUDE>0.0')
	newf.append('<OBJECT-SOLAR-LATITUDE>0.0')
	newf.append('<OBJECT-STAR-TYPE>G')
	newf.append('<OBJECT-STAR-TEMPERATURE>5777')
	newf.append('<OBJECT-OBS-LONGITUDE>%.1f' % phase)
	newf.append('<OBJECT-OBS-LATITUDE>0.00')
	newf.append('<OBJECT-SEASON>%.1f' % phase)
	newf.append('<OBJECT-PERIOD>%.2f' % period)

	newf.append('<GEOMETRY>Observatory')	
	newf.append('<GEOMETRY-OBS-ALTITUDE>%.3f' % distance)
	newf.append('<GEOMETRY-ALTITUDE-UNIT>pc')
	newf.append('<GEOMETRY-STAR-DISTANCE>-1.000000e+00')
	newf.append('<GEOMETRY-PLANET-FRACTION>1.0')
	newf.append('<GEOMETRY-BRDFSCALER>1.000')	
	newf.append('<GEOMETRY-STAR-FRACTION>0.000000e+00')
	newf.append('<GEOMETRY-PLANET-FRACTION>1.0')
	newf.append('<GEOMETRY-PHASE>%.1f' % phase)
	newf.append('<GEOMETRY-STAR-DISTANCE>1.000000e+00')

	newf.append('<ATMOSPHERE-WEIGHT>28.97')
	newf.append('<ATMOSPHERE-DESCRIPTION>ICON')
	newf.append('<ATMOSPHERE-PRESSURE>1')
	newf.append('<ATMOSPHERE-PUNIT>bar')
	newf.append('<ATMOSPHERE-STRUCTURE>Equilibrium')
	
	newf.append('<ATMOSPHERE-NGAS>8')
	newf.append('<ATMOSPHERE-GAS>N2,O2,CO2,CH4,N2O,CO,O3,H2O')
	newf.append('<ATMOSPHERE-TYPE>HIT[22],HIT[7],HIT[2],HIT[6],HIT[4],HIT[5],HIT[3],HIT[1]')
	newf.append('<ATMOSPHERE-ABUN>78,20.9,400,1.6,0.3,0.1,0.01,2')
	newf.append('<ATMOSPHERE-UNIT>pct,pct,ppm,ppm,ppm,ppm,ppm,pct')
	#newf.append('<ATMOSPHERE-LAYERS>0')
	#newf.append('<ATMOSPHERE-LAYERS-MOLECULES>H2O')
	#newf.append('<ATMOSPHERE-NMAX>1')
	#newf.append('<ATMOSPHERE-LMAX>11')
	#newf.append('<ATMOSPHERE-NAERO>1')
	#newf.append('<ATMOSPHERE-AEROS>WaterIce')
	#newf.append('<ATMOSPHERE-ATYPE>Warren_ice_HRI')
	#newf.append('<ATMOSPHERE-AABUN>1')
	#newf.append('<ATMOSPHERE-AUNIT>scl')

	# JWST 
	newf.append('<GENERATOR-INSTRUMENT>user') #: JWST/MIRI is the Mid-Infrared Instrument onboard the James Webb Space Telescope. The low resolution spectroscopy (LRS) configuration samples the 5 to 12 um spectral region with a resolving power of 100 (at 7.5um), and observations can be performed with a 0.5 arcsec slit or via slitless spectroscopy. Fringing and other systematic sources of noise have been identified in this instrument, yet these effects are not included in the noise simulator. Read noise is for FAST readout (32 e-/pixel/read) and for slitless measurements.
	newf.append('<GENERATOR-RANGE1>5')
			 
	newf.append('<GENERATOR-RANGE2>12')
	newf.append('<GENERATOR-RANGEUNIT>um')
	newf.append('<GENERATOR-RESOLUTION>0.0654')
	newf.append('<GENERATOR-RESOLUTIONUNIT>um')
	newf.append('<GENERATOR-TELESCOPE>SINGLE')
	newf.append('<GENERATOR-DIAMTELE>5.64')
	newf.append('<GENERATOR-BEAM>1.0')
	newf.append('<GENERATOR-BEAM-UNIT>diameter')
	newf.append('<GENERATOR-TELESCOPE1>1')
	newf.append('<GENERATOR-TELESCOPE2>2.0')
	newf.append('<GENERATOR-TELESCOPE3>1.0')
	newf.append('<GENERATOR-NOISE>CCD')
	newf.append('<GENERATOR-NOISE1>32')
	newf.append('<GENERATOR-NOISE2>0.2')
	newf.append('<GENERATOR-NOISEOTEMP>50')
	newf.append('<GENERATOR-NOISEOEFF>0.00@4.52,0.04@4.72,0.07@4.90,0.12@4.98,0.16@5.13,0.18@5.18,0.20@5.24,0.23@5.39,0.25@5.53,0.27@5.88,0.29@6.14,0.30@6.37,0.30@6.60,0.29@6.89,0.29@7.23,0.30@7.55,0.31@7.75,0.33@8.07,0.32@8.48,0.32@8.85,0.31@9.17,0.29@9.57,0.27@9.95,0.26@10.30,0.24@10.56,0.22@10.79,0.20@10.96,0.17@11.25,0.15@11.48,0.13@11.74,0.11@12.09,0.09@12.40,0.08@12.52')
	newf.append('<GENERATOR-NOISEOEMIS>0.10')
	newf.append('<GENERATOR-NOISETIME>2')
	newf.append('<GENERATOR-NOISEFRAMES>%.1f' % (ttransit*ntransits/0.2))
	newf.append('<GENERATOR-NOISEPIXELS>0.76@5.01,1.03@5.65,1.44@6.57,1.87@7.54,2.17@8.24,2.49@8.95,2.76@9.55,3.08@10.30,3.44@11.03,3.72@11.69,4.03@12.35,4.30@13.02')
	newf.append('<GENERATOR-NOISEWELL>250000')
	newf.append('<GENERATOR-TRANS-APPLY>N')
	newf.append('<GENERATOR-TRANS-SHOW>N')
	newf.append('<GENERATOR-LOGRAD>N')
	newf.append('<GENERATOR-GAS-MODEL>Y')
	newf.append('<GENERATOR-CONT-MODEL>Y')
	newf.append('<GENERATOR-CONT-STELLAR>Y')
	newf.append('<GENERATOR-RADUNITS>ppm')
	newf.append('<GENERATOR-RESOLUTIONKERNEL>N')
	newf.append('<GENERATOR-TRANS>02-01')


	vars = '<ATMOSPHERE-GCM-PARAMETERS>'
	vars = vars + str("%d,%d,%d,%.1f,%.1f,%.2f,%.2f" %(sz[2],sz[1],sz[0],lon[0],lat[0],lon[1]-lon[0],lat[1]-lat[0]))
	vars = vars + ',Winds,Temperature,Tsurf,Albedo,Pressure' #,H2O,WaterIce' #,Water,WaterIce'
	newf.append(vars)

	with open(fileout,'w') as fw:
		for i in newf: fw.write(i+'\n')
	with open(fileout,'ab') as fb:
		if sys.version_info>=(3,0,0): bc=fb.write(bytes('<BINARY>',encoding = 'utf-8'))
		else: bc=fb.write('<BINARY>')
		fb.write(np.asarray(uk,order='C'))
		fb.write(np.asarray(vk,order='C'))
		fb.write(np.asarray(tmp,order='C'))
		fb.write(np.asarray(tsurf,order='C'))
		fb.write(np.asarray(albedo,order='C'))
		fb.write(np.log10(np.asarray(press3D,order='C')))
		#fb.write(np.log10(np.asarray(h2o,order='C')))
		#fb.write(np.log10(np.asarray(Water,order='C'))) #water cloud Reff
		#fb.write(np.log10(np.asarray(WaterIce,order='C'))) #ice cloud mmr
		#fb.write(np.log10(np.asarray(h2o,order='C')))
		#fb.write(np.log10(np.asarray(Water_size,order='C'))) # water cloud Reff
		#fb.write(np.log10(np.asarray(WaterIce_size,order='C'))) # ice cloud Reff
		if sys.version_info>=(3,0,0): bc=fb.write(bytes('</BINARY>',encoding = 'utf-8'))
		else: bc=fb.write('</BINARY>')
	fb.close()

#End convert

if __name__ == "__main__":
	convertgcm()