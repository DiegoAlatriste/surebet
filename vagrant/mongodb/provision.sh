#!/usr/bin/env bash

echo "Import the public key used by the package management system..."
apt-key adv --keyserver hkp://keyserver.ubuntu.com:80 --recv 7F0CEB10

echo "Create a list file for MongoDB..."
echo "deb http://repo.mongodb.org/apt/ubuntu "$(lsb_release -sc)"/mongodb-org/3.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-3.0.list

echo "Reload local package database..."
apt-get update >/dev/null 2>&1

echo "Install the latest MongoDB packages..."
# For a specific version: sudo apt-get install -y mongodb-org=3.0.3 mongodb-org-server=3.0.3 mongodb-org-shell=3.0.3 mongodb-org-mongos=3.0.3 mongodb-org-tools=3.0.3
apt-get install -y mongodb-org

# The MongoDB instance stores its data files in /var/lib/mongodb and its log files in /var/log/mongodb by default, and runs using the mongodb user account.
# If you change the user that runs the MongoDB process, 
# you must modify the access control rights to the /var/lib/mongodb and /var/log/mongodb directories to give this user access to these directories.
echo "You should create a new database and import the backup"
echo "Create new database (from mongo console)"
echo "use projects"
echo "Import backup (from ubuntu command line)"
echo "mongoimport --db projects --collection bets --file bets.backup.json"
echo ""
echo "You should configure mongodb server to accept remote connections"
echo "sudo vi /etc/mongod.conf"
echo "Comment this line: bind_ip = 127.0.0.1"
