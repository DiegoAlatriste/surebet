#!/bin/bash -i

echo $'\n\nCleaning snapshots and logs from Zookeeper'
echo      "------------------------------------------"
echo "Files from directory /var/lib/zookeeper/version-2 will be removed..."
sudo java -cp /usr/share/java/zookeeper-3.4.5.jar:/usr/share/java/slf4j-log4j12-1.7.5.jar:/usr/share/java/slf4j-api-1.7.5.jar:/usr/share/java/log4j-1.2-1.2.17.jar:/etc/zookeeper/conf org.apache.zookeeper.server.PurgeTxnLog /var/lib/zookeeper /var/lib/zookeeper -n 3
