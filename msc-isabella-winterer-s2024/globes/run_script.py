
import os
from pathlib import Path
import icon  # code to convert and call API
import time
import sys

def log(msg, level="INFO"):
    colors = {
        "INFO": "\033[94m",    # blau
        "STEP": "\033[92m",    # grün
        "WARN": "\033[93m",    # gelb
        "ERR":  "\033[91m",    # rot
        "END":  "\033[0m",
    }
    c = colors.get(level, "")
    print(f"{c}[{level}] {msg}{colors['END']}")
    sys.stdout.flush()


# stars to observe and the distances between star and planet
STARS = [
    #{"star_type": "M8", "star_radius": 0.1, "star_temperature": 3000, "distances": [0.10, 0.20, 0.50, 0.80, 1.00]},
    {"star_type": "M5", "star_radius": 0.2, "star_temperature": 3500, "distances": [0.10, 0.20, 0.50, 0.80, 1.00]},
    #{"star_type": "M3", "star_radius": 0.3, "star_temperature": 4000, "distances": [0.10, 0.20, 0.50, 0.80, 1.00]},
    #{"star_type": "K5", "star_radius": 0.5, "star_temperature": 4800, "distances": [0.10, 0.20, 0.50, 0.80, 1.00]},
    #{"star_type": "K0", "star_radius": 0.8, "star_temperature": 5200, "distances": [0.10, 0.20, 0.50, 0.80, 1.00]},
   # {"star_type": "G2", "star_radius": 1.0, "star_temperature": 5778, "distances": [0.10, 0.20, 0.50, 0.80, 1.00]},
    #{"star_type": "G0", "star_radius": 1.2, "star_temperature": 6000, "distances": [0.10, 0.20, 0.50, 0.80, 1.00]},
]



#FILE_2D = "/jetfs/home/a11810641/a11810641/amip_atm_2d_1979-1984.nc"
#FILE_3D = "/jetfs/home/a11810641/a11810641/amip_atm_3d_1979-1984.nc"
path = "/srvfs/webdata/scratch/bsc-ertschnig-2025/"
FILE_2D = path + '/amip_atm_2d_daily_ml_19830501T000000Z.r180x90.nc'
FILE_3D = path + '/amip_atm_3d_daily_ml_19830501T000000Z.r180x90.nc'

CONFIG_DIR = "/jetfs/home/a11810641/a11810641/msc-isabella-winterer-s2024/globes/19.10._configs"
RESULT_DIR = "/jetfs/home/a11810641/a11810641/msc-isabella-winterer-s2024/globes/19.10_results_trans"
ITIME = 5

def main():
    Path(CONFIG_DIR).mkdir(parents=True, exist_ok=True)
    Path(RESULT_DIR).mkdir(parents=True, exist_ok=True)

    for star in STARS:
        log(f"Star type {star['star_type']} (T={star['star_temperature']} K, R={star['star_radius']})", "STEP")
        for dist in star["distances"]:
            log(f"→ Distance {dist} AU", "INFO")
            for layer in range(0, 31):
                log(f"   Processing layer {layer} …", "INFO")
                start = time.time()

                params = {
                    "star_distance": dist,
                    "star_radius": star["star_radius"],
                    "star_type": star["star_type"],
                    "star_temperature": star["star_temperature"],
                    "layer": layer,
                }

                cfg_name = f"{star['star_type']}_dist_{dist}_layer_{layer}.dat"
                file_cfg = os.path.join(CONFIG_DIR, cfg_name)

                try:
                    icon.convertgcm(FILE_2D, FILE_3D, params, fileout=file_cfg,itime=ITIME)
                    icon.call_api(file_cfg=file_cfg, result_dir=RESULT_DIR, type='trn')
                    log(f"✔ Done in {time.time()-start:.1f}s → {file_cfg}", "STEP")
                except Exception as e:
                    log(f"✖ Error at {star['star_type']} dist={dist} layer={layer}: {e}", "ERR")

if __name__ == "__main__":
    main()
