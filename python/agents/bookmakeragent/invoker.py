import sys
from bookmakeragent.thread_dump import trace_start
from bookmakeragent.trader import BetTrader
from bookmakeragent.settings import AGENTS_CONFIG
from bookmakeragent.error_manager import print_stack_trace
from bookmakeragent.factory import parseParameters


def start(args):
    try:
        params = parseParameters(args[1:])
        if 'debug' in params:
            if params['debug'] == 'True':
                # Thread dump every 4'
                trace_start("logs/%s.html" % params['bookmaker'], interval=4*60)
        app = BetTrader(args)
        app.start()
    except KeyError:
        print_stack_trace()
        print("Check in the bookmaker used <%s> is in the list below." % args[1])
        print("Allowed bookmakers <%s>" % AGENTS_CONFIG.keys())

if __name__ == "__main__":
    if len(sys.argv) == 3:
        start(sys.argv)
    else:
        print('Wrong number of arguments')
        print('Number of arguments: %d arguments' % len(sys.argv))
        print('Argument List: %s' % str(sys.argv))
        print('Please, invoke the agent using: invoker.py bookmaker=<bookmaker name> sport=<sport key>')
