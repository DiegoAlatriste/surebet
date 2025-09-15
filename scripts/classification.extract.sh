#!/bin/bash -i

echo "Processing Storm log files and reading Redis cache"
echo "--------------------------------------------------"
python /vagrant/python/agents/bookmakeragent/bookmakeragent/classification_etl.py
