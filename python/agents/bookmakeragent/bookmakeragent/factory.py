import re
from bookmakeragent.settings import AGENTS_CONFIG
from bookmakeragent.settings import WEBAGENT_MODULES
from bookmakeragent.settings import SPIDER_MODULES


class Singleton(type):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super(Singleton, cls).__call__(*args, **kwargs)
        return cls._instances[cls]


class AgentFactory(object):
    __metaclass__ = Singleton

    def getClass(self, module_name, class_name, type_name):
        instance_module = getattr(__import__(module_name), type_name)
        return getattr(instance_module, class_name)

    def getInstance(self, parameters):
        args = parseParameters(parameters)
        if 'bookmaker' in args.keys() and 'sport' in args.keys():
            bookmaker = args['bookmaker']
            sport = args['sport']
            agent_settings = AGENTS_CONFIG[bookmaker]
            webagent_class_ = self.getClass(WEBAGENT_MODULES[0], agent_settings['classes']['webagent'], 'webagents')
            spider_class_ = self.getClass(SPIDER_MODULES[0], agent_settings['classes']['spider'], 'spiders')
            webagent_instance = webagent_class_(bookmaker=bookmaker, sport=sport)
            spider_instance = spider_class_(bookmaker=bookmaker, sport=sport)

            return agent_settings, bookmaker, sport, webagent_instance, spider_instance
        else:
            raise KeyError("<bookmaker> and <sport> parameter are required")


def parseParameters(parameters):
    args = {}
    if parameters != None:
        for param in parameters:
            pattern = re.compile(ur'(\w+)=(\\?[\'|\"])(.*?)\2', re.UNICODE)
            param_matched = re.match(pattern, param)
            if param_matched == None:
                pattern = re.compile(ur'(\w+)=(.*)', re.UNICODE)
                param_matched = re.match(pattern, param)
                args[param_matched.group(1)] = param_matched.group(2)
            else:
                args[param_matched.group(1)] = param_matched.group(3)
    return args