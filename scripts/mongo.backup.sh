#!/usr/bin/env bash

db_name="projects"
current_year=`date +'%Y'`
collection_name="bets.$current_year"
file_path="/vagrant/vagrant/mongodb/bets.$current_year.backup.json"

echo "Exporting the collection called $collection_name from $db_name database..."
mongoexport --db $db_name --collection $collection_name --out $file_path
echo "Backup stored in file $file_path"
