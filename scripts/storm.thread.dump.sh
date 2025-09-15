#!/bin/bash -i

# Java thread dump
# ps -eLo pid,ppid,lwp,nlwp,pcpu,stime,etime,comm | grep java

echo $'Doing a thread dump for java (Storm) process'
PID=`ps -ax | grep "java -client" | cut -d " " -f-2 | cut -c2-6 | sed -n 1p`
# DATE="`date +%y`_`date +%m`_`date +%d`.log" 
DATE="`date +%Y_%m_%d_%HH_%MM`"
echo "Java process ID: $PID"
jstack -l $PID > "/vagrant/java_thread_dump.$DATE.log"
echo "Java thread dump log file saved @ /vagrant/java_thread_dump.$DATE.log"
 