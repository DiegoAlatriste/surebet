import sys
from bookmakeragent.error_manager import print_stack_trace
from bookmakeragent.schedulers import *


def get_class(module_name, class_name, type_name):
    instance_module = getattr(__import__(module_name), type_name)
    return getattr(instance_module, class_name)


def run(args):
    try:
        class_prefix = args[1]
        class_name = "%sScheduler" % class_prefix
        scheduler_class = get_class("bookmakeragent.schedulers", class_name, 'schedulers')
        scheduler = scheduler_class()
        scheduler.start()
        results = scheduler.scrape_scheduled_events()
        scheduler.shutdown()
        create_plots(results, scheduler.spider.name)
    except KeyError:
        print_stack_trace()
        print("Check in the bookmaker used <%s> is valid." % args[1])


if __name__ == "__main__":
    if len(sys.argv) == 2:
        run(sys.argv)
    else:
        print('Wrong number of arguments')
        print('Number of arguments: %d arguments' % len(sys.argv))
        print('Argument List: %s' % str(sys.argv))
        print('Please, invoke the scheduler using: plot_scheduled_games.py <bookmaker: WilliamHill Interwetten Bet365>')
