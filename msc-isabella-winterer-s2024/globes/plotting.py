"""def plot_results_by_layers(output_files, type='rad'):
    
    Plots the results from the PSG API, grouping layers into one plot per star type and distance.

    Parameters:
    -----------
    output_files : list of str
        List of file paths containing the PSG outputs.
    type : str, optional
        Type of data to plot. Options are:
        - 'rad': Radiative transfer
        - 'trans': Transmission spectrum
        Defaults to 'rad'.

    Outputs:
    --------
    - Saves individual plots for each star type and distance combination.
    

    # Group output files by star type and distance
    grouped_files = defaultdict(list)
    for file_path in output_files:
        # Extract star type and distance from file name
        parts = file_path.split("_")
        star_type = parts[0]
        distance = parts[2].split("dist")[0]
        key = (star_type, distance)
        grouped_files[key].append(file_path)

    for (star_type, distance), files in grouped_files.items():
        plt.figure(figsize=(10, 6))

        for file_path in files:
            # Parse layer from the file name
            layer = int(file_path.split("_layer_")[1].split(".txt")[0])

            # Parse data
            data = parse_response(file_path)

            # Plot layer data
            if type == 'rad':
                plt.plot(data[:, 0], data[:, 5], label=f'Layer {layer}')
            elif type == 'trans':
                plt.plot(data[:, 0], data[:, 1], label=f'Layer {layer}')

        # Customize the plot
        plt.xscale('log')
        plt.xlabel('Wavelength (um)')
        plt.ylabel('Contrast (ppm)')
        plt.title(f'Results for {star_type} at {distance} pc')
        plt.grid()
        plt.legend()
        plt.tight_layout()

        # Save the plot
        plt.savefig(f"plots/{star_type}_dist_{distance}_layers.png")
        plt.close()"""


import os
import numpy as np
import matplotlib.pyplot as plt
import glob

class PSGPlotter:
    def __init__(self, data_dir):
        """
        Initialize the PSGPlotter with a directory containing PSG API output files.

        :param data_dir: Directory containing the .txt files from PSG simulations.
        """
        self.data_dir = data_dir
        self.files = glob.glob(os.path.join(self.data_dir, "*.rad.txt"))

    def load_psg_data(self, file_path):
        """
        Reads a PSG API output file and extracts wavelength & transit contrast.

        :param file_path: Path to the .txt file.
        :return: (wavelength, transit) numpy arrays
        """
        data = []
        with open(file_path, 'r') as file:
            for line in file:
                # Skip header lines and empty lines
                if not line.strip() or not line[0].isdigit():
                    continue
                parts = line.split()
                try:
                    wavelength = float(parts[0])  # Wavelength in microns
                    transit = float(parts[4])  # Transit contrast in ppm
                    data.append((wavelength, transit))
                except (IndexError, ValueError):
                    continue

        return np.array(data) if data else None

    def plot_fixed_layer(self, star_type, layer):
        """
        Plots transit spectra for a fixed layer, varying distances for a given star.

        :param star_type: The star type to filter (e.g., "M8", "G2").
        :param layer: The layer index to fix.
        """
        plt.figure(figsize=(10, 6))
        plt.title(f"Transit Spectra - Star: {star_type}, Layer: {layer}")
        plt.xlabel("Wavelength [μm]")
        plt.ylabel("Transit Contrast [ppm]")

        for file in self.files:
            if f"{star_type}_" in file and f"strdst_{float(distance):.2f}" in file:
                data = self.load_psg_data(file)
                if data is not None:
                    distance = file.split("_strdst_")[1].split("_")[0]
                    plt.plot(data[:, 0], data[:, 1], label=f"Distance {distance} AU")

        plt.legend()
        plt.grid(True)
        plt.xscale("log")
        plt.tight_layout()
        plt.show()

    def plot_fixed_distance(self, star_type, distance):
        """
        Plots transit spectra for a fixed distance, varying layers for a given star.

        :param star_type: The star type to filter (e.g., "M8", "G2").
        :param distance: The distance to fix (e.g., "0.1").
        """
        plt.figure(figsize=(10, 6))
        plt.title(f"Transit Spectra - Star: {star_type}, Distance: {distance} AU")
        plt.xlabel("Wavelength [μm]")
        plt.ylabel("Transit Contrast [ppm]")

        for file in self.files:
            if f"{star_type}_" in file and f"strdst_{distance}" in file:
                data = self.load_psg_data(file)
                if data is not None:
                    layer = file.split("_cldlyr_")[1].split(".")[0]
                    plt.plot(data[:, 0], data[:, 1], label=f"Layer {layer}")

        handles, labels = plt.gca().get_legend_handles_labels()
        if handles:
            plt.legend()
        plt.grid(True)
        plt.xscale("log")
        plt.tight_layout()
        plt.show()

    def plot_fixed_layer_distance(self, layer, distance):
        """
        Plots transit spectra for a fixed layer and distance, varying star types.

        :param layer: The layer index to fix.
        :param distance: The distance to fix (e.g., "0.1").
        """

        formatted_distance = f"{float(distance):.2f}"
        layer = str(layer)

        files = os.listdir(self.data_dir)
        relevant_files = [f for f in files if f"strdst_{formatted_distance}" in f and f"cldlyr_{layer}" in f]

        if not relevant_files:
            print(f"Keine Dateien für Layer {layer} und Distance {formatted_distance} gefunden.")
            return

        plt.figure(figsize=(10, 6))

        for file in relevant_files:
            file_path = os.path.join(self.data_dir, file)
            try:
                data = np.genfromtxt(file_path)
                if data.ndim != 2 or data.shape[1] < 6:
                    print(f"WARNUNG: Datei {file} hat unerwartetes Format.")
                    continue
                star_type = file.split("_")[0]
                plt.plot(data[:, 0], data[:, 4], label=star_type)
            except Exception as e:
                print(f"Fehler beim Einlesen von {file}: {e}")
                continue

        plt.xscale("log")
        plt.xlabel("Wavelength [μm]")
        plt.ylabel("Transit Contrast [ppm]")
        plt.title(f"Transit Spectra - Layer: {layer}, Distance: {formatted_distance} AU")
        handles, labels = plt.gca().get_legend_handles_labels()
        if handles:
            plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.show()


# Example Usage:
if __name__ == "__main__":
    data_directory = "api_results"  # Change this to your PSG output directory
    plotter = PSGPlotter(data_directory)

    # Example Plots:
    plotter.plot_fixed_layer("M8", "0")  # All distances for M8 at layer 0
    plotter.plot_fixed_distance("M8", "0.1")  # All layers for M8 at 0.1 AU
    plotter.plot_fixed_layer_distance("0", "0.1")  # All stars at layer 0, 0.1 AU