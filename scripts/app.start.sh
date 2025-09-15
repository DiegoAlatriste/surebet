#!/bin/bash -i

echo "Starting Flask web app"
echo "----------------------"
python /vagrant/python/webapp/app.py > /tmp/liveodds.webapp.log 2>&1 &
echo "Web app launched"
echo
echo
echo
echo "Starting Storm topology"
echo "-----------------------"
echo "Starting nimbus server..."
storm nimbus > /tmp/nimbus.log 2>&1 &
sleep 15
echo "Nimbus server started"
echo
echo "Starting UI..."
storm ui > /tmp/ui.log 2>&1 &
sleep 10
echo "UI app started"
echo
echo "Starting supervisor..."
storm supervisor > /tmp/supervisor.log 2>&1 &
sleep 15
echo "Supervisor server started"
echo
echo "Deploying Storm topology..."
storm jar /vagrant/java/target/es-surebet-stream-0.0.2-SNAPSHOT-jar-with-dependencies.jar es.surebet.stream.odds.LiveOddsTopology LiveOdds
echo "Storm topology deployed"
