#!/bin/bash -i

echo ""
echo "Get the full normalization cache"
echo "--------------------------------"

echo ""
echo "Current normalizations keys"
echo "---------------------------"
redis-cli KEYS "normal*"

echo ""
echo ""
echo "Current normalizations values"
echo "-----------------------------"
redis-cli KEYS "normal*" | while read key; do redis-cli GET "$key"; done
