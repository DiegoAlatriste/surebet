#!/bin/bash -i

# Redis key patterns
# odds:<sport>:<live|future>:<normalized-game-description>
# odds:<sport>:<live|future>:<normalized-game-description>:counter
# games:<sport>:<day as yyyy/MM/dd> 
# normal:<bookmaker>:<sport>:<player1 name in bookmaker>:<player2 name in bookmaker>:...

echo $'\n\nDeleting game odds and counters'
echo       "-------------------------------"
redis-cli KEYS "odds*"
echo $'\nResult:'
redis-cli KEYS "odds*" | xargs --delim='\n' redis-cli DEL

echo $'\n\nDeleting scheduled games'
echo      "------------------------"
redis-cli KEYS "games*"
echo $'\nResult:'
redis-cli KEYS "games*" | xargs --delim='\n' redis-cli DEL

echo $'\n\nDeleting game normalizations cache'
echo      "----------------------------------"
redis-cli KEYS "normal*"
echo $'\nResult:'
redis-cli KEYS "normal*" | xargs --delim='\n' redis-cli DEL
echo $'\n'
