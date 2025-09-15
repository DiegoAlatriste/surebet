import logging
import logging.handlers

handlers = {}

def get_logger_instance(module_name, bookmaker):
    # formatter = logging.Formatter("%(asctime)s [%(threadName)-12.12s] [%(levelname)-5.5s] [%(name)-18s] %(message)s")
    # print("Calling get_logger_instance with parameter: ['%s','%s']" % (module_name, bookmaker))
    logger = logging.getLogger(module_name)
    logger.setLevel(logging.INFO)

    if  not bookmaker in handlers:
        MAX_SIZE_BYTES = 100 * 1024 * 1024   # 100 MB
        LOG_FILENAME = "logs\%s_agent.log" % bookmaker.replace(" ", "").lower()
        NUMBER_OF_FILES = 5
        handler = logging.handlers.RotatingFileHandler(LOG_FILENAME, maxBytes=MAX_SIZE_BYTES, backupCount=NUMBER_OF_FILES)
        formatter = logging.Formatter("%(asctime)s %(levelname)-5.5s %(name)-20s %(message)s")
        handler.setFormatter(formatter)
        handlers[bookmaker] = handler

    logger.addHandler(handlers[bookmaker])
    # formatter = logging.Formatter("%(asctime)s %(levelname)-5.5s %(name)-20s %(message)s")
    # handler = logging.StreamHandler()
    # handler.setFormatter(formatter)
    # logger.addHandler(handler)

    return logger