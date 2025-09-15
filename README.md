# Sure Bet Trader

**Sure Bet Trader** is a system for sports betting that allows you to know the return on investment (ROI) in advance. It automatically detects sure bets (arbitrage opportunities) across multiple bookmakers and facilitates their execution.

---

## 🧩 System Components

The system is composed of the following components:

- An [Apache Storm] topology for processing real-time odds data and detecting sure bets.

- Several Python agents built with [Selenium WebDriver] and [Scrapy] for scraping odds and placing bets on various bookmaker websites.

- A web application built using the [Flask] and [KnockoutJS] frameworks to manage, visualize, and execute bets.

- [Redis] used both as a caching layer and a [pub/sub] system. Odds data is published to a Redis channel and consumed by a Storm Spout component.

- [MongoDB] used as a persistent data store to keep track of all executed bets and perform analysis.

---

## 📁 Project Structure

The source code is organized as follows:

- **`java/`** – A [Maven]-based Java project containing the source code for the [Apache Storm] topology.

- **`python/`**:
  - `agents/` – Python code for the [Selenium WebDriver] and [Scrapy] agents.
  - `webapp/` – Source code for the [Flask] web application.

- **`scripts/`** – Shell and batch scripts to:
  - Launch the [Apache Storm] topology, web application, and agents
  - Clean the [Redis] database
  - Back up the [MongoDB] instance
  - Remove old transaction logs from [Zookeeper]

- **`vagrant/`** – Contains configuration for two [Vagrant] environments:
  - One box with [Apache Storm], [Redis], and [Flask]
  - Another box with [MongoDB]

---

## 🚀 Getting Started
 
Follow these steps to run the system locally using [Vagrant]:

### 1. Install [Vagrant]

Download and install Vagrant from the [official website](https://www.vagrantup.com/).

### 2. Set Up Storm, Redis & Flask Box

From the directory `vagrant/storm_redis_flask`, run:

```sh
$ vagrant up
```

Note: This may take several minutes the first time.

### 3. Set Up MongoDB Box

From the directory `vagrant/mongodb`, run:

```sh
$ vagrant up
```

### 4. SSH into Both Boxes

Run:

```sh
$ vagrant ssh
```

Open two terminals if you need access to both boxes simultaneously.

### 5. Configure Redis Keys

In the `storm-redis-flask` box, run:

```sh
$ /vagrant/scripts/redis.set.sh
```

### 6. Compile the Storm Topology

Still inside the `storm-redis-flask` box:

```sh
$ mvn clean
$ mvn package
```

### 7. Start the Topology and Web App

```sh
$ /vagrant/scripts/app.start.sh
```

### 8. Monitor Logs

Check logs in the following directory: `/opt/storm/apache-storm-0.9.5/logs`. Pay special attention to files named `worker*.log`.

### 9. Access the Web Application

From your host machine, open your browser and go to: http://192.168.56.30:5000/

### 10. Launch the Bookmaker Agents

From your Windows host machine, execute:

```cmd
$SURE_BET_FOLDER/scripts/agent.app.bat
```

> __Important__: Before launching the agents, make sure to set your user credentials for each bookmaker in the following file: `python/agents/bookmakeragent/bookmakeragent/settings.pyp`. Each agent requires valid login credentials to access the bookmaker websites and place bets.

---

## 📚 External Dependencies

[Apache Storm]:https://storm.apache.org/
[Selenium Web Driver]:http://selenium-python.readthedocs.org/en/latest/api.html
[Scrapy]:http://scrapy.org/
[Flask]:http://flask.pocoo.org/
[KnockoutJS]:http://knockoutjs.com/
[Redis]:http://redis.io/
[pub/sub]:http://redis.io/topics/pubsub
[MongoDB]:https://www.mongodb.org/
[Maven]:https://maven.apache.org/
[Zookeeper]:https://zookeeper.apache.org/
[Vagrant]:https://www.vagrantup.com/

---

## 🛠️ Notes

The project is designed for development and testing using local Vagrant-based environments.

Make sure ports and virtual network configurations do not conflict with existing services.
