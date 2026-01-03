"""
NetCDF GCM Data Conversion and API Integration Script

This script processes General Circulation Model (GCM) outputs stored in NetCDF files 
and converts them into a format suitable for submission to an external Planetary 
Spectrum Generator (PSG) API. The script also provides functionalities to call the 
API and visualize the results.

Modules:
--------
1. `convertgcm`: Converts GCM NetCDF data into ASCII and binary format for API submission.
2. `call_api`: Submits the converted data to the PSG API for processing.
3. `parse_response`: Parses the PSG API response file and extracts relevant data.
4. `plot`: Plots the output results from the PSG API.

Dependencies:
-------------
- Python 3.x
- `numpy`
- `netCDF4`
- `matplotlib`

Usage:
------
1. Prepare the NetCDF files containing 2D and 3D GCM outputs.
2. Use `convertgcm` to process the files into the required format.
3. Call `call_api` to submit the formatted data to the PSG API.
4. Use `plot` to visualize the results from the API.

Functions:
----------
"""


import sys
import os
import numpy as np
from netCDF4 import Dataset as ncdf
import matplotlib.pyplot as plt
from collections import defaultdict
from itertools import product

path = '/jetfs/home/a11810641/a11810641/'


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



def update_parameters(param_file, updates):
    """
    Updates the star parameters file with new values.

    Parameters:
    -----------
    param_file : str
        Path to the parameter file.
    updates : dict
        Dictionary containing parameter updates.
    """
    params = load_parameters(param_file)
    params.update(updates)

    with open(param_file, 'w') as f:
        for key, value in params.items():
            f.write(f"{key}={value}\n")


def calculate_albedo(filein2d):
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
        rsutcs = np.array(nc.variables['rsutcs'][5,:])  # Outgoing shortwave radiation (clear sky)
        rsdt = np.array(nc.variables['rsdt'][5,:])      # Incoming shortwave radiation

        # Calculate albedo and handle division by zero
        albedo = np.where(rsdt > 0, rsutcs / rsdt, 0.3)

    return albedo



def convertgcm(filein2d, filein3d, fileout='icon.dat', param_file='star_params.txt', itime=5):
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
    params = load_parameters(param_file)
    max_layer = int(params.get('layer', -1))

    nfile = ncdf(filein2d)
    nfile2 = ncdf(filein3d)

    # Extract variables
    uk = np.array((nfile2.variables['ua'])[itime,::-1])                               # u-wind component
    vk = np.array((nfile2.variables['va'])[itime,::-1])                               # v-wind component
    lat = (nfile.variables['lat'])[:]                                           # latitude
    lon = (nfile.variables['lon'])[:]                                           # longitude
    tmp = np.array((nfile2.variables['ta'])[itime,::-1])                              # temperature in K (in level)
    tmp = np.where((tmp>100) & (np.isfinite(tmp)), tmp, 300.0)
    albedo = (nfile.variables['albedo'])[itime, :]    #calculate_albedo(filein2d)                                         # albedeo from radiation fluxes

    tsurf = np.array((nfile.variables['ts'])[itime,:])                              # Ground temperature (K)
    tsurf = np.where((tsurf>100) & (np.isfinite(tsurf)), tsurf, 288.0)

	#layer = np.array((nfile2.variables['height'])[:])

    sz = np.shape(tmp)                                                          # shape of 3D files
    press3D = np.array((nfile2.variables['pfull'])[itime,::-1])*1e-5                  # 3D pressure


    h2o = np.array((nfile2.variables['hus'])[itime,::-1])                          # specific humidity in kg/kg
    h2o = np.where((h2o>0) & (np.isfinite(h2o)), h2o, 1e-30)
    h2o = h2o/(1.0-h2o); h2o = h2o*(28.0/18.0)                                  # Water vapor abundance [molecules/molecule]

    Water = np.array((nfile2.variables['clw'])[itime,::-1])                        # Liquid water clouds in kg/kg
    Water = np.where((Water>0) & (np.isfinite(Water)), Water, 1e-30)

    WaterIce = np.array((nfile2.variables['cli'])[itime,::-1])                     # Water ice clouds in kg/kg
    WaterIce = np.where((WaterIce>0) & (np.isfinite(WaterIce)), WaterIce, 1e-30)

    # select up to a certain layer, above that layer values are set to 1e-30    
    if max_layer > 0: 
        WaterIce[max_layer:, :, :] = 1e-30
        Water[max_layer:, :, :] = 1e-30   

    newf = [
		'<OBJECT>Planet',
        '<OBJECT-NAME>Earth',
        f"<OBJECT-DIAMETER>{params['diameter']}",
        f"<OBJECT-GRAVITY>{params['gravity']}",
        '<OBJECT-GRAVITY-UNIT>g',
        f"<OBJECT-STAR-DISTANCE>{params['star_distance']}",
        f"<OBJECT-STAR-TYPE>{params['star_type']}",
        f"<OBJECT-STAR-TEMPERATURE>{params['star_temperature']}",
        f"<OBJECT-OBS-LONGITUDE>{params.get('obs_longitude', 180)}",
        f"<OBJECT-OBS-LATITUDE>{params.get('obs_latitude', 0)}",
        f"<GEOMETRY-OBS-ALTITUDE>{params.get('obs_altitude', 1)}",
        '<GEOMETRY-ALTITUDE-UNIT>pc',
        '<ATMOSPHERE-PRESSURE>1',
        '<ATMOSPHERE-PUNIT>bar',
        '<ATMOSPHERE-NGAS>8',
        '<ATMOSPHERE-GAS>N2,O2,CO2,CH4,N2O,CO,O3,H2O',
        '<ATMOSPHERE-UNIT>pct,pct,ppm,ppm,ppm,ppm,ppm,scl',
        '<ATMOSPHERE-NAERO>2',
        '<ATMOSPHERE-AEROS>WaterIce,Water',
        '<ATMOSPHERE-ATYPE>Warren_ice_HRI,Downing_Williams_Water_HRI',
        '<ATMOSPHERE-AABUN>1,1',
        '<ATMOSPHERE-AUNIT>scl,scl',
        '<ATMOSPHERE-NMAX>2',
        '<ATMOSPHERE-LMAX>11',
        '<GENERATOR-INSTRUMENT>JWST_MIRI-LRS',
        '<GENERATOR-RANGE1>5.00',
        '<GENERATOR-RANGE2>12.00',
        '<GENERATOR-RANGEUNIT>um',
        '<GENERATOR-RESOLUTION>0.0654',
        '<GENERATOR-RESOLUTIONUNIT>um',
        '<GENERATOR-TELESCOPE>SINGLE',
        '<GENERATOR-DIAMTELE>5.64',
        '<GENERATOR-BEAM>1.0',
        '<GENERATOR-BEAM-UNIT>diameter',
        '<GENERATOR-TELESCOPE1>1',
        '<GENERATOR-TELESCOPE2>2.0',
        '<GENERATOR-TELESCOPE3>1.0',
        '<GENERATOR-NOISE>CCD',
        '<GENERATOR-NOISE1>32',
        '<GENERATOR-NOISE2>0.2',
        '<GENERATOR-NOISEOTEMP>50',
        '<GENERATOR-NOISEOEFF>0.00@4.52,0.04@4.72,0.07@4.90,0.12@4.98,0.16@5.13,0.18@5.18,0.20@5.24,0.23@5.39,0.25@5.53,0.27@5.88,0.29@6.14,0.30@6.37,0.30@6.60,0.29@6.89,0.29@7.23,0.30@7.55,0.31@7.75,0.33@8.07,0.32@8.48,0.32@8.85,0.31@9.17,0.29@9.57,0.27@9.95,0.26@10.30,0.24@10.56,0.22@10.79,0.20@10.96,0.17@11.25,0.15@11.48,0.13@11.74,0.11@12.09,0.09@12.40,0.08@12.52',
        '<GENERATOR-NOISEOEMIS>0.10',
        '<GENERATOR-NOISETIME>0.2',
        '<GENERATOR-NOISEFRAMES>100',
        '<GENERATOR-NOISEPIXELS>0.76@5.01,1.03@5.65,1.44@6.57,1.87@7.54,2.17@8.24,2.49@8.95,2.76@9.55,3.08@10.30,3.44@11.03,3.72@11.69,4.03@12.35,4.30@13.02',
        '<GENERATOR-NOISEWELL>250000',
        '<GENERATOR-TRANS-APPLY>N',
        '<GENERATOR-TRANS-SHOW>N',
        '<GENERATOR-LOGRAD>N',
        '<GENERATOR-GAS-MODEL>Y',
        '<GENERATOR-CONT-MODEL>Y',
        '<GENERATOR-CONT-STELLAR>Y',
        '<GENERATOR-RADUNITS>ppm',
        '<GENERATOR-RESOLUTIONKERNEL>N',
        '<GENERATOR-TRANS>02-01'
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
		#fb.write(np.log10(np.asarray(h2o,order='C')))
		#fb.write(np.log10(np.asarray(Water_size,order='C'))) # water cloud Reff
		#fb.write(np.log10(np.asarray(WaterIce_size,order='C'))) # ice cloud Reff
        if sys.version_info>=(3,0,0): bc=fb.write(bytes('</BINARY>',encoding = 'utf-8'))
        else: bc=fb.write('</BINARY>')
    fb.close()
#End convert

def call_api(file_cfg, type='rad', output_file='api_results.txt'):
    """
    Submits the converted GCM data to the PSG API using `os.system`.

    Parameters:
    -----------
    file_cfg : str
        Path to the configuration file.
    type : str, optional
        Type of simulation to request from the API. Options are:
        - 'rad': Radiative transfer
        - 'trans': Transmission spectrum
        Defaults to 'rad'.
    output_file : str, optional
        File to save the API response. Defaults to 'api_results.txt'.

    Outputs:
    --------
    - Saves the API response to a file and returns the file name.
    """
    psg_url = 'https://psg.gsfc.nasa.gov/api.php'

    command = (
        f"curl -d app=globes -d type={type} -d whdr=y --data-urlencode file@{file_cfg} {psg_url} > {output_file}"
    )

    # Execute the command
    os.system(command)

    print(f"API call completed. Results saved to {output_file}.")
    return output_file

def parse_response(file_path):
    """
    Parses the PSG API response file and extracts relevant data.

    Parameters:
    -----------
    file_path : str
        Path to the file containing the API response.

    Returns:
    --------
    np.ndarray
        Parsed data as a NumPy array.
    """
    try:
        data = np.genfromtxt(file_path)
        return data
    except Exception as e:
        raise ValueError(f"Failed to parse API response: {e}")

def plot_results(file_paths, type='rad'):
    """
    Plots the results from the PSG API for multiple files.

    Parameters:
    -----------
    file_path : str
        Path to the file containing the API response.
    file_paths : list of str
        List of file paths containing the API responses.
    type : str, optional
        Type of data to plot. Options are:
        - 'rad': Radiative transfer

    Outputs:
    --------
    - Displays the plot showing wavelength vs contrast.
    - Displays the plot showing wavelength vs contrast for multiple responses.
    """

    plt.figure(figsize=(10, 6))

    for file_path in file_paths:
        data = parse_response(file_path)
        label = os.path.basename(file_path).replace('.txt', '')

        if type == 'rad':
            plt.plot(data[:, 0], data[:, 5], label=f'{label} Transit')
            #plt.plot(data[:, 0], data[:, 4], label=f'{label} Earth')
        elif type == 'trans':
            plt.plot(data[:, 0], data[:, 1], label=f'{label} Transmission Spectrum')



    plt.xscale('log')
    plt.xlabel('Wavelength (um)')
    plt.grid()
    plt.legend()
    plt.title('PSG Results')
    plt.savefig('radiance_spectrum.png')
    plt.savefig('plot.png')
    plt.show()


	

if __name__ == "__main__":

'''
    example_stars_file = "/jetfs/home/a11810641/a11810641/msc-isabella-winterer-s2024/globes/test_star.txt"
    star_params_file = "/jetfs/home/a11810641/a11810641/msc-isabella-winterer-s2024/globes/star_params.txt"
    config_directory = "/jetfs/home/a11810641/a11810641/msc-isabella-winterer-s2024/globes/icon_cfg"
    result_directory = "/jetfs/home/a11810641/a11810641/msc-isabella-winterer-s2024/globes/api_results"
    file_2d = path + 'amip_atm_2d_1979-1984.nc'
    file_3d = path + 'amip_atm_3d_1979-1984.nc'

    generate_configs_and_run(
        star_file=example_stars_file,
        param_file=star_params_file,
        config_dir=config_directory,
        result_dir=result_directory,
        filein2d=file_2d,
        filein3d=file_3d
    )

        # Plot all results
    #plot_results(output_files, type='rad')
 '''

    file_cfg = "icon_cfg.dat"
    file_2d = path + 'amip_atm_2d_1979-1984.nc'
    file_3d = path + 'amip_atm_3d_1979-1984.nc'
    param_file = "/jetfs/home/a11810641/a11810641/msc-isabella-winterer-s2024/globes/star_params.txt"
    
    distances = [1.0, 1.5]  # [1.0, 0.02925]
    star_types = ['G']  # ['G', 'M'] 
    star_temperatures = [5777.0]  # [5777.0, 2550]
    layers = [10, -1]
    output_files = []

    try:
        # Generate all combinations of parameters
        param_combinations = product(distances, star_types, star_temperatures, layers)

        for distance, star_type, star_temperature, layer in param_combinations:
            # Update the distance in the star parameters file
            updates = {
                'star_distance': distance,
                'star_type': star_type,
                'star_temperature': star_temperature,
                'layer': layer
            }
            update_parameters(param_file, updates)

            # Create a unique configuration filename
            file_cfg = f"icon_cfg/distance_{distance:.1f}_temp_{star_temperature}_type_{star_type}_layer_{layer}.dat"
            convertgcm(filein2d=file_2d, filein3d=file_3d, fileout=file_cfg, param_file=param_file)

            # Call the PSG API and save the results
            output_file = f"api_results/distance_{distance:.1f}_temp_{star_temperature}_type_{star_type}_layer_{layer}.txt"
            call_api(file_cfg, type='rad', output_file=output_file)
            output_files.append(output_file)
            print(output_files)

        # Plot all results
        plot_results(output_files, type='rad')

    except Exception as e:
        print(f"An error occurred: {e}")

