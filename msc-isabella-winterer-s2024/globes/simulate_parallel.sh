#!/bin/bash
#SBATCH --job-name=psg_array
#SBATCH --output=/jetfs/home/a11810641/a11810641/logfiles/psg/psg_%A_%a.out
#SBATCH --error=/jetfs/home/a11810641/a11810641/logfiles/psg/psg_%A_%a.err
#SBATCH --partition=all
#SBATCH -N 1
#SBATCH --ntasks=1
#SBATCH --time=02:00:00
#SBATCH --array=0-6           # <N-1>: Gesamtanzahl der Zeilen in deiner Parametertabelle - 1
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=isabella.winterer@univie.ac.at


source activate myenv
# Lese Zeile aus Datei mit Parametern
PARAM_FILE="/jetfs/home/a11810641/a11810641/msc-isabella-winterer-s2024/globes/example_stars.txt"
PARAMS=$(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" $PARAM_FILE)

# Spalte Werte aus der Zeile
STAR_TYPE=$(echo $PARAMS | cut -d',' -f1)
STAR_RADIUS=$(echo $PARAMS | cut -d',' -f2)
STAR_TEMPERATURE=$(echo $PARAMS | cut -d',' -f3)
DISTANCES=$(echo $PARAMS | cut -d',' -f4)

echo "Running job $SLURM_ARRAY_TASK_ID: $STAR_TYPE"

for DISTANCE in $DISTANCES; do
  for LAYER in $(seq 0 5 45); do
    PARAM_TXT="params_${STAR_TYPE}_${DISTANCE}_${LAYER}.txt"
    cp star_params.txt $PARAM_TXT
    sed -i "s/^star_distance=.*/star_distance=$DISTANCE/" $PARAM_TXT
    sed -i "s/^star_radius=.*/star_radius=$STAR_RADIUS/" $PARAM_TXT
    sed -i "s/^star_type=.*/star_type=$STAR_TYPE/" $PARAM_TXT
    sed -i "s/^star_temperature=.*/star_temperature=$STAR_TEMPERATURE/" $PARAM_TXT
    sed -i "s/^layer=.*/layer=$LAYER/" $PARAM_TXT

    # Starte Simulation
    python icon.py --param_file $PARAM_TXT

    rm $PARAM_TXT
    sleep 10  # Vermeide API-Überlastung
  done
done