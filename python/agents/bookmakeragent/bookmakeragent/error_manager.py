import traceback


class MessageError(Exception):

    def __init__(self, value):
        self.value = value

    def __str__(self):
        return repr(self.value)


def print_stack_trace():
    print '>>> traceback <<<'
    traceback.print_exc()
    print '>>> end of traceback <<<'
