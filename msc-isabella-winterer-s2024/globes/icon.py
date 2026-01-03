"""
NetCDF GCM Data Conversion and API Integration Script

This script processes General Circulation Model (GCM) outputs stored in NetCDF files 
and converts them into a format suitable for submission to an external Planetary 
Spectrum Generator (PSG) API. The script also provides functionalities to call the 
API.

Modules:
--------
1. `convertgcm`: Converts GCM NetCDF data into ASCII and binary format for API submission.
2. `call_api`: Submits the converted data to the PSG API for processing.

Dependencies:
-------------
- Python 3.x
- `numpy`
- `netCDF4`

Usage:
------
1. Prepare the NetCDF files containing 2D and 3D GCM outputs.
2. Use `convertgcm` to process the files into the required format.
3. Call `call_api` to submit the formatted data to the PSG API.

Functions:
----------
"""


import sys
import os
import argparse
import numpy as np
from netCDF4 import Dataset as ncdf
from itertools import product
import subprocess

path = '/jetfs/home/a11810641/a11810641/'  # path to the directory of the data

'''def calculate_albedo(filein2d):
    """
    Calculates the albedo using radiation fluxes from a 2D NetCDF file.

    Parameters:
    -----------
    filein2d : str
        Path to the NetCDF file containing 2D radiation flux data.

    Returns:
    --------
    np.ndarray
        Albedo values calculated from the TOA radiation fluxes.
    """
    with ncdf(filein2d, 'r') as nc:
        # Read the necessary variables
            rsdscs = np.array(nc.variables['rsdscs'][5,:])  # Outgoing shortwave radiation (clear sky)
            rsuscs = np.array(nc.variables['rsuscs'][5,:])      # Incoming shortwave radiation
            rsdt = np.array(nc.variables['rsdt'][5,:])
        # Calculate albedo and handle division by zero
        albedo = np.where(rsdt > 0,rsuscs/rsdscs , 0.3)
    return albedo'''


def load_parameters(param_file):
    """
    Loads star-related parameters from an external file.

    Parameters:
    -----------
    param_file : str
        Path to the parameter file.

    Returns:
    --------
    dict
        Dictionary containing star-related parameters.
    """
    params = {}
    with open(param_file, 'r') as f:
        for line in f:
            key, value = line.strip().split('=')
            params[key.strip()] = float(value.strip()) if value.replace('.', '', 1).isdigit() else value.strip()
    return params


def convertgcm(filein2d, filein3d,params, fileout='icon.dat', itime=5):
    """
    Converts GCM NetCDF data into ASCII and binary format.

    Parameters:
    -----------
    filein2d : str
        Path to the NetCDF file containing 2D data.
    filein3d : str
        Path to the NetCDF file containing 3D data.
    fileout : str, optional
        Output file name to save the formatted data. Defaults to 'icon.dat'.
    param_file : str, optional
        Path to the file containing star-related parameters. Defaults to 'star_params.txt'.
    itime : int, optional
        Time index for data extraction. Defaults to 0.

    Outputs:
    --------
    - Writes ASCII and binary data to the specified output file.
    """
    
    max_layer = params['star_distance']

    nfile = ncdf(filein2d)
    nfile2 = ncdf(filein3d)

    # Extract variables
    uk = np.array((nfile2.variables['ua'])[itime,::-1])                         # u-wind component
    vk = np.array((nfile2.variables['va'])[itime,::-1])                         # v-wind component
    lat = (nfile.variables['lat'])[:]                                           # latitude
    lon = (nfile.variables['lon'])[:]                                           # longitude
    tmp = np.array((nfile2.variables['ta'])[itime,::-1])                        # temperature in K (in level)
    tmp = np.where((tmp>100) & (np.isfinite(tmp)), tmp, 300.0)
    albedo = (nfile.variables['albedo'])[itime, :]                              # albedeo from radiation fluxes

    tsurf = np.array((nfile.variables['ts'])[itime,:])                          # Ground temperature (K)
    tsurf = np.where((tsurf>100) & (np.isfinite(tsurf)), tsurf, 288.0)

    sz = np.shape(tmp)                                                          # shape of 3D files
    press3D = np.array((nfile2.variables['pfull'])[itime,::-1])*1e-5            # 3D pressure

    h2o = np.array((nfile2.variables['hus'])[itime,::-1])                       # specific humidity in kg/kg
    h2o = np.where((h2o>0) & (np.isfinite(h2o)), h2o, 0)
    h2o = h2o/(1.0-h2o); h2o = h2o*(28.0/18.0)                                  # Water vapor abundance [molecules/molecule]

    Water = np.array((nfile2.variables['clw'])[itime,::-1])                     # Liquid water clouds in kg/kg
    Water = np.where((Water>0) & (np.isfinite(Water)), Water, 0)

    WaterIce = np.array((nfile2.variables['cli'])[itime,::-1])                  # Water ice clouds in kg/kg
    WaterIce = np.where((WaterIce>0) & (np.isfinite(WaterIce)), WaterIce, 0)

    # select up to a certain layer, above that layer values are set to 1e-30    
    if max_layer >= 0: 
        WaterIce[int(max_layer):, :, :] = 1e-30
        Water[int(max_layer):, :, :] = 1e-30   


    newf = [
# ----------------------------- Object ---------------------------------------------
        '<OBJECT>Exoplanet',
        '<OBJECT-NAME>Earth',
        '<OBJECT-DIAMETER>12742',
        '<OBJECT-GRAVITY>9.81',
        '<OBJECT-GRAVITY-UNIT>g',
        '<OBJECT-STAR-VELOCITY>0.0',             # 0 means that we neglect Doppler shift effects on spectrum
        '<OBJECT-SOLAR-LONGITUDE>0.0',
        '<OBJECT-SOLAR-LATITUDE>0.0',
        '<OBJECT-INCLINATION>90',
        '<OBJECT-SEASON>180',
        f"<OBJECT-STAR-DISTANCE>{params['star_distance']}",
        f"<OBJECT-STAR-RADIUS>{params['star_radius']}",
        f"<OBJECT-STAR-TYPE>{params['star_type']}",
        f"<OBJECT-STAR-TEMPERATURE>{params['star_temperature']}",
        '<OBJECT-OBS-LONGITUDE>180',
        '<OBJECT-OBS-LATITUDE>0',
        '<OBJECT-POSITION-ANGLE>0.00',

# ----------------------------- Geometry --------------------------------------------
        '<GEOMETRY>Observatory',
        '<GEOMETRY-OFFSET-NS>0.0',
        '<GEOMETRY-OFFSET-EW>0.0',
        '<GEOMETRY-OFFSET-UNIT>arcsec',
        '<GEOMETRY-OBS-ALTITUDE>1',
        '<GEOMETRY-ALTITUDE-UNIT>pc',

# ----------------------------- Atmosphere ------------------------------------------
        '<ATMOSPHERE-WEIGHT>28.97',
        '<ATMOSPHERE-DESCRIPTION>ICON climate model simulation',
        '<ATMOSPHERE-WEIGHT>28.97',        
        '<ATMOSPHERE-PRESSURE>1.0',
        '<ATMOSPHERE-PUNIT>bar',
        '<ATMOSPHERE-STRUCTURE>Equilibrium',
        '<ATMOSPHERE-NGAS>8',
        '<ATMOSPHERE-GAS>N2,O2,CO2,CH4,N2O,CO,O3,H2O',
        '<ATMOSPHERE-TYPE>HIT[22],HIT[7],HIT[2],HIT[6],HIT[4],HIT[5],HIT[3],HIT[1]',
        '<ATMOSPHERE-ABUN>78,20.9,400,1.6,0.3,0.1,0.01,1',
        '<ATMOSPHERE-UNIT>pct,pct,ppm,ppm,ppm,ppm,ppm,scl',
        '<ATMOSPHERE-NAERO>2',
        '<ATMOSPHERE-AEROS>WaterIce,Water',
        '<ATMOSPHERE-ATYPE>Warren_ice_HRI,Downing_Williams_Water_HRI',
        '<ATMOSPHERE-AABUN>1,1',
        '<ATMOSPHERE-AUNIT>scl,scl',
        '<ATMOSPHERE-ASIZE>30,10',              # effective radius of aerosols
        '<ATMOSPHERE-ASIZEUNIT>um',             # units for effective radius
        '<ATMOSPHERE-NMAX>20',                  # for scattering calculations, set to high values here but that might not be needed or even used internally for transit calculations
        '<ATMOSPHERE-LMAX>80',

# ----------------------------- Instrument -------------------------------------------
        '<GENERATOR-INSTRUMENT>user',           # user defined hypothetical instrument
        '<GENERATOR-TELESCOPE>SINGLE',          # type of telescope, for JWST-like single dish is the correct choice
        '<GENERATOR-RANGE1>0.5',                # spectral range in um
        '<GENERATOR-RANGE2>30.0',
        '<GENERATOR-RANGEUNIT>um',
        '<GENERATOR-RESOLUTION>0.1',            # instrument-specific resolution
        '<GENERATOR-RESOLUTIONUNIT>um',         # in um 
        '<GENERATOR-GCM-BINNING>1',             # binning applied to the GCM data for each radiative-transfer (greater is faster but less accurate, minimum is 1 --> full resolution)
        '<GENERATOR-NOISE>N',                   # no noise
        '<GENERATOR-TRANS-APPLY>N',             # set to no for a space-based observatory
        '<GENERATOR-TRANS-SHOW>N',              # set to no for a space-based observatory
        '<GENERATOR-GAS-MODEL>Y',               # include gas molecular spectral signatures
        '<GENERATOR-CONT-MODEL>Y',              # include continuum signatures as generated by the surface and the star
        '<GENERATOR-CONT-STELLAR>Y',            # include stellar absorption signatures in the reflected sunlight / stellar spectra
        # output settings
        '<GENERATOR-LOGRAD>N',                  # flag indicating whether to show the spectra employing a logarithmic scale
        '<GENERATOR-RADUNITS>ppm',              # radiation unit for the generated spectra, see full list of permitted keywords in PSG handbook: 'Modeling > Radiation Units' section
                                                # ppm, rkm, W/m2/um(?)
        '<GENERATOR-RESOLUTIONKERNEL>N',        # convolution kernel applied to the spectra, default is 'N'
	]
	

    vars = '<ATMOSPHERE-GCM-PARAMETERS>'
    vars = vars + str("%d,%d,%d,%.1f,%.1f,%.2f,%.2f" %(sz[2],sz[1],sz[0],lon[0],lat[0],lon[1]-lon[0],lat[1]-lat[0]))
    vars = vars + ',Winds,Temperature,Tsurf,Albedo,Pressure,H2O,WaterIce,Water'
    newf.append(vars)

    with open(fileout,'w') as fw:
        for i in newf: fw.write(i+'\n')
    with open(fileout,'ab') as fb:
        if sys.version_info>=(3,0,0): bc=fb.write(bytes('<BINARY>',encoding = 'utf-8'))
        else: bc=fb.write('<BINARY>')
        fb.write(np.asarray(uk,order='C',dtype=np.float32))
        fb.write(np.asarray(vk,order='C',dtype=np.float32))
        fb.write(np.asarray(tmp,order='C',dtype=np.float32))
        fb.write(np.asarray(tsurf,order='C',dtype=np.float32))
        fb.write(np.asarray(albedo,order='C',dtype=np.float32))
        fb.write(np.log10(np.asarray(press3D,order='C',dtype=np.float32)))
        fb.write(np.log10(np.asarray(h2o,order='C',dtype=np.float32)))
        fb.write(np.log10(np.asarray(WaterIce,order='C',dtype=np.float32))) #ice cloud mmr
        fb.write(np.log10(np.asarray(Water,order='C',dtype=np.float32))) #water cloud Reff
        if sys.version_info>=(3,0,0): bc=fb.write(bytes('</BINARY>',encoding = 'utf-8'))
        else: bc=fb.write('</BINARY>')
    fb.close()


def call_api(file_cfg, result_dir, type='rad'):
    """
    Submits the configuration file to PSG API and saves the results.

    Parameters:
    -----------
    file_cfg : str
        The path to the configuration file.
    result_dir : str
        Directory where the API results will be saved.
    type : str, optional
        The type of simulation (default is 'rad').
    """
    # Extract the base name of the configuration file to create output file name
    base_name = os.path.splitext(os.path.basename(file_cfg))[0]
    output_file = os.path.join(result_dir, f"{base_name}.txt")

    psg_url = "http://psg.jet02.img.univie.ac.at:8000/api.php"
    cmd = f"curl -d app=globes -d type={type} -d whdr=y --data-urlencode file@{file_cfg} {psg_url} > {output_file}"

    print(f"Calling PSG API for {file_cfg} -> {output_file}")
    try:
        # Run the command synchronously
        subprocess.run(cmd, shell=True, check=True)
        
        # Check if the output file exists and is non-empty
        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            print(f"API response saved to {output_file}")
        else:
            print(f"Error: API response not saved. Check PSG configuration or network.")
    except subprocess.CalledProcessError as e:
        print(f"Error calling PSG API: {e}")

