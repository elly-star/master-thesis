import os
import numpy as np
import pandas as pd
import xarray as xr

def read_psg_output(filepath):
    try:
        data = np.genfromtxt(filepath, comments='#')
        if data.size == 0 or data.ndim != 2 or data.shape[1] < 6:
            raise ValueError("Unbrauchbare oder leere Datei")
        return data
    except Exception as e:
        print(f"⚠️  Datei übersprungen: {filepath} — {e}")
        return None

def compute_transit_peaks(results_folder, output_filename="transit_peak_differences.nc"):
    target_min_wl = 8.86
    target_max_wl = 9.45
    records = []

    for filename in sorted(os.listdir(results_folder)):
        if filename.endswith(".txt"):
            filepath = os.path.join(results_folder, filename)
            data = read_psg_output(filepath)

            if data is None:
                continue

            try:
                wl = data[:, 0]
                tc = data[:, 5]

                min_idx = np.argmin(np.abs(wl - target_min_wl))
                max_idx = np.argmin(np.abs(wl - target_max_wl))
                min_val = tc[min_idx]
                max_val = tc[max_idx]
                delta = max_val - min_val

                parts = filename.replace(".txt", "").split("_")
                star_type = parts[0]
                distance = float(parts[2])
                layer = int(parts[4])

                records.append({
                    "file": filename,
                    "star_type": star_type,
                    "distance": distance,
                    "layer": layer,
                    "min_wavelength": wl[min_idx],
                    "min_value": min_val,
                    "max_wavelength": wl[max_idx],
                    "max_value": max_val,
                    "delta_ppm": delta
                })
            except Exception as e:
                print(f"❌ Fehler bei Verarbeitung von {filename}: {e}")

    if not records:
        print("🚫 Keine gültigen Dateien verarbeitet.")
        return

    df = pd.DataFrame(records)

    # Nur numerische Spalten mitteln
    grouped = df.groupby(["star_type", "distance", "layer"])
    df = grouped[["min_wavelength", "min_value", "max_wavelength", "max_value", "delta_ppm"]].mean().reset_index()

    ds = xr.Dataset.from_dataframe(df.set_index(["star_type", "distance", "layer"]))
    ds.to_netcdf(output_filename)
    print(f"✅ Ergebnisse gespeichert in: {output_filename}")

if __name__ == "__main__":
    compute_transit_peaks("/jetfs/home/a11810641/a11810641/msc-isabella-winterer-s2024/globes/results")

