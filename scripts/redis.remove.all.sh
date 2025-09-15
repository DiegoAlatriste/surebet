#!/bin/bash -i

echo "Removing all the keys from the current database"
echo "-----------------------------------------------"
redis-cli FLUSHDB
