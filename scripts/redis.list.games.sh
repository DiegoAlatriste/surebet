#!/bin/bash -i

# Redis key pattern
# scheduled_games:<sport>:<day as yyyy/MM/dd> 

NOW=$(date +"%Y-%m-%d")

echo "Live games for $NOW"
echo "-------------------------"

echo ""
echo "Football games"
echo "--------------"
redis-cli SMEMBERS "games:Football:$NOW"

echo ""
echo "Tennis games"
echo "------------"
redis-cli SMEMBERS "games:Tennis:$NOW"

echo ""
echo "Basketball games"
echo "----------------"
redis-cli SMEMBERS "games:Basketball:$NOW"

echo ""
echo "Handball games"
echo "--------------"
redis-cli SMEMBERS "games:Handball:$NOW"
