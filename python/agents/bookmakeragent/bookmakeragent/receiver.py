import json
import traceback
from threading import Thread
from pprint import pprint
from redis import StrictRedis
from bookmakeragent.settings import REDIS_INSTANCE
from bookmakeragent.settings import TRADER_CHANNEL


class Receiver(Thread):

    def __init__(self):
        Thread.__init__(self)
        self.redis = StrictRedis(host=REDIS_INSTANCE['ip'], port=REDIS_INSTANCE['port'], db=REDIS_INSTANCE['database'])
        self.pubsub = self.redis.pubsub()
        self.pubsub.subscribe(TRADER_CHANNEL)

    def run(self):
        for item in self.pubsub.listen():
            type = item['type']
            if type == 'message':
                print("\nMessage received")
                try:
                    message = json.loads(item['data'])
                    pprint(message)
                    if 'action' in message:
                        if message['action'] == "quit":
                            self.pubsub.unsubscribe()
                            print("Shutting down the receiver")
                            break
                except:
                    print("An exception has been thrown in on_message caused by %s" % item)
                    print '>>> traceback <<<'
                    traceback.print_exc()
                    print '>>> end of traceback <<<'

def start():
    print("Starting the receiver...")
    receiver = Receiver()
    receiver.start()
    print("Receiver started.")

if __name__ == "__main__":
    start()

