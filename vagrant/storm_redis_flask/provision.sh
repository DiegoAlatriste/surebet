#!/bin/bash -i

# The following are documented (and stolen from) here:
#   http://redsymbol.net/articles/unofficial-bash-strict-mode/
#
# In case that link dies, here's the simple version:
# 1) -e means if there's an error, stop execution.
# 2) -u means if we reference an undefined variable, blow up.
# 3) -o pipefail means that if a step in a pipe fails, the whole pipe fails, which in combination with 1) means
#    that the script as a whole fails.

set -euo pipefail

sudo apt-get update -y

sudo apt-get -y install default-jdk maven vim zookeeper zookeeperd redis-server \
    python-software-properties python-pip python tree

sudo apt-get -y install build-essential python-dev

sudo pip install flask redis pymongo

echo "Storm..."
# TODO maybe make this use the best mirror always?
sudo rm -rf /opt/storm
sudo mkdir /opt/storm
cd /opt/storm
sudo wget http://mirror.cogentco.com/pub/apache/storm/apache-storm-0.9.5/apache-storm-0.9.5.tar.gz
sudo tar xvzf apache-storm-0.9.5.tar.gz
sudo rm apache-storm-0.9.5.tar.gz
sudo chmod +x /opt/storm/apache-storm-0.9.5/bin/storm
sudo unlink /usr/bin/storm
sudo ln -s /opt/storm/apache-storm-0.9.5/bin/storm /usr/bin/storm
sudo mkdir /opt/storm/apache-storm-0.9.5/logs
sudo chown -R vagrant:vagrant /opt/storm/apache-storm-0.9.5/logs



echo "You should change the config file redis.conf manually"
echo "sudo vi /etc/redis/redis.conf"
echo "the line"
echo "bind 127.0.0.1"
echo "for"
echo "bind 0.0.0.0"

echo "You should change the timezone manually"
echo "sudo dpkg-reconfigure tzdata"

echo "You should configure zookeeper snapshots properly"
echo "sudo vi /etc/zookeeper/conf/zoo.conf"
echo "Auto purge feature keeps this number of most recent snapshots"
echo "and the corresponding transaction logs"
echo "autopurge.snapRetainCount=3"
echo "Time interval in hours for triggering the purge task"
echo "autopurge.purgeInterval=24"

echo "before updating the box: mvn package to download all the libraries required to compile the topology"
echo "udpate the box: vagrant box update"