#!/bin/bash
# Download the full dataset
mkdir -p data_full
cp data/marathons.csv data/bq_standards.csv data_full/
curl -L -o data_full/all_marathons_final.csv "https://zenodo.org/records/6959864/files/all_marathons_final.csv?download=1"
