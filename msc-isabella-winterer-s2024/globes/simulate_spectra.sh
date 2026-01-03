#!/bin/bash
#SBATCH --job-name=icon_psg
#SBATCH --output=/jetfs/home/a11810641/a11810641/logfiles/psg/icon_psg_%A_%a.out
#SBATCH --error=/jetfs/home/a11810641/a11810641/logfiles/psg/icon_psg_%A_%a.err
#SBATCH --partition=all
#SBATCH -N 1  
#SBATCH --ntasks=1
#SBATCH --mem=16G
#SBATCH --time=20:00:00
#SBATCH --mail-type=END,FAIL             # Mail notifications (END, FAIL)
#SBATCH --mail-user=isabella.winterer@univie.ac.at # Your email address


# Load necessary modules
#module load python/3.8.5
#module load netcdf4

# Activate virtual environment
source activate myenv


while IFS=',' read -r STAR_TYPE STAR_RADIUS STAR_TEMPERATURE STAR_DISTANCES; do
    echo "Eingelesen: STAR_TYPE=$STAR_TYPE, STAR_RADIUS=$STAR_RADIUS, STAR_TEMPERATURE=$STAR_TEMPERATURE, STAR_DISTANCES=$STAR_DISTANCES"
    
    # Fix: Distances in test_star.txt are space-separated, so we split them correctly
    for DISTANCE in $(echo $STAR_DISTANCES | tr ' ' '\n'); do
        echo "Processing Distance: $DISTANCE"
        
        for LAYER in $(seq 0 5 45); do
            echo "Processing Layer: $LAYER"

            PARAM_FILE="star_params_${STAR_TYPE}_${DISTANCE}_${LAYER}.txt"
            cp star_params.txt "$PARAM_FILE"
            sed -i "s/^star_distance=.*/star_distance=$DISTANCE/" "$PARAM_FILE"
            sed -i "s/^star_radius=.*/star_radius=$STAR_RADIUS/" "$PARAM_FILE"
            sed -i "s/^star_type=.*/star_type=$STAR_TYPE/" "$PARAM_FILE"
            sed -i "s/^star_temperature=.*/star_temperature=$STAR_TEMPERATURE/" "$PARAM_FILE"
            sed -i "s/^layer=.*/layer=$LAYER/" "$PARAM_FILE"

            echo "Running icon.py with $PARAM_FILE"
            python icon.py --param_file "$PARAM_FILE"

            rm "$PARAM_FILE"

            sleep 5
        done
    done
done < example_stars.txt

