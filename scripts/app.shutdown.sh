#!/bin/bash -i

echo "Shutting down Flask web app"
echo "--------------------------"
PID=`ps -ax | grep "python" | cut -d " " -f-2 | cut -c2-6 | sed -n 1p`
echo "Flash web app process ID: $PID"
kill -9 $PID
echo "Flash web app process killed"
echo
echo
echo
echo "Shutting down Storm topology"
echo "---------------------------"
echo "Undeploying Storm topology..."
storm kill LiveOdds
echo "Storm topology undeployed"
echo
echo "Stopping the supervisor process..."
PID=`ps -ax | grep "supervisor" | cut -d " " -f-2 | cut -c2-6 | sed -n 1p`
echo "Supervisor Storm process ID: $PID"
kill -9 $PID
echo "Storm supervisor process killed"
sleep 5
echo
echo "Stopping the ui app process..."
PID=`ps -ax | grep "storm.ui" | cut -d " " -f-2 | cut -c2-6 | sed -n 1p`
echo "UI app process ID: $PID"
kill -9 $PID
echo "Storm UI process killed"
sleep 5
echo
echo "Stopping down the nimbus process..."
PID=`ps -ax | grep "nimbus" | cut -d " " -f-2 | cut -c2-6 | sed -n 1p`
echo "Nimbus Storm process ID: $PID"
kill -9 $PID
echo "Storm nimbus process killed"
