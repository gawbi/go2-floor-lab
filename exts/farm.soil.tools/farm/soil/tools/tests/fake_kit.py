"""가짜 아이작 심: 창 대신 기록만 남겨요
진짜 화면은 없지만, 버튼을 누른 척할 수 있어요"""
import sys
import types

BUTTONS, STAGE, COMMANDS = {}, [None], {}


class Widget:
    """무엇이든 될 수 있는 가짜 부품"""
    def __init__(self, text='', clicked_fn=None, **k):
        self.text, self.frame = text, self
        if clicked_fn:
            BUTTONS[text] = clicked_fn

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass


def execute(name, **how):
    """명령을 실행하고, 되돌리기용으로 쌓아둬요"""
    c = COMMANDS[name](**how)
    c.do()
    HISTORY.append(c)


HISTORY = []


def install():
    def module(name, **things):
        m = types.ModuleType(name)
        m.__dict__.update(things)
        sys.modules[name] = m
        return m
    context = types.SimpleNamespace(
        get_stage=lambda: STAGE[0])
    module('omni')
    module('omni.kit')
    module('omni.ext', IExt=object)
    module('omni.ui', Window=Widget, VStack=Widget,
           Button=Widget, Label=Widget)
    module('omni.usd', get_context=lambda: context)
    module('omni.kit.commands', Command=object,
           execute=execute,
           register=lambda c: COMMANDS.update(
               {c.__name__: c}),
           unregister=lambda c: COMMANDS.pop(
               c.__name__))
    for name in ('ext', 'ui', 'usd', 'kit'):
        setattr(sys.modules['omni'], name,
                sys.modules['omni.' + name])
    sys.modules['omni.kit'].commands = (
        sys.modules['omni.kit.commands'])
