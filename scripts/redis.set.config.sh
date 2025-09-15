#!/bin/bash -i

echo "Showing config keys"
echo "-------------------"
redis-cli KEYS "config:*"

echo "Showing current config key values"
echo "---------------------------------"
redis-cli KEYS "config:*" | xargs --delim='\n' redis-cli GET

echo "Setting new config key values"
echo "-----------------------------"
redis-cli HMSET config:sports:bookmakers "Football" "bet365"
redis-cli HMSET config:sports:bookmakers "Tennis" "bet365"
redis-cli HMSET config:sports:bookmakers "Basketball" "William Hill"
redis-cli HMSET config:sports:bookmakers "Handball" "William Hill"

