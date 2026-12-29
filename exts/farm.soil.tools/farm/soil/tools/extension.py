"""얼굴: 창과 버튼. 계산은 전부 logic에게 시켜요"""
import weakref
import omni.ext
import omni.ui as ui
import omni.usd
import omni.kit.commands as commands
from . import logic

SOIL = '/World/Soil'


def scene():
    return omni.usd.get_context().get_stage()


class SetFriction(commands.Command):
    """되돌릴 수 있는 마찰 바꾸기 (Ctrl+Z)"""
    def __init__(self, mu):
        self.mu = mu

    def do(self):
        self.box = logic.keep(scene(), SOIL)
        logic.set_friction(scene(), SOIL, self.mu)

    def undo(self):
        logic.put_back(self.box)


class ScatterStones(commands.Command):
    """되돌릴 수 있는 돌 뿌리기"""
    def __init__(self, count, seed):
        self.count, self.seed = count, seed

    def do(self):
        self.box = logic.keep(scene(), logic.STONES)
        logic.scatter(scene(), self.count, self.seed)

    def undo(self):
        logic.put_back(self.box)


class SoilTools(omni.ext.IExt):
    def on_startup(self, ext_id):
        """켜질 때: 창을 만들고 버튼을 놓아요"""
        me = weakref.proxy(self)   # 약하게 잡기
        commands.register(SetFriction)
        commands.register(ScatterStones)
        self.win = ui.Window('흙 도구', width=320)
        with self.win.frame, ui.VStack(spacing=8):
            for name in logic.FLOORS:
                ui.Button(name, clicked_fn=lambda
                          n=name: me.pick(n))
            ui.Button('돌 뿌리기', clicked_fn=lambda:
                      me.stones())
            self.note = ui.Label('바닥을 골라주세요')

    def pick(self, name):
        """바닥 버튼을 눌렀을 때"""
        mu = logic.FLOORS[name]
        try:
            commands.execute('SetFriction', mu=mu)
            self.note.text = f'{name}: 마찰 {mu}'
        except ValueError as e:    # 이유를 보여주기
            self.note.text = f'안 됐어요. {e}'

    def stones(self, count=20, seed=1):
        commands.execute('ScatterStones',
                         count=count, seed=seed)
        self.note.text = f'돌 {count}개, 시드 {seed}'

    def on_shutdown(self):
        """꺼질 때: 만든 걸 전부 치워요"""
        commands.unregister(SetFriction)
        commands.unregister(ScatterStones)
        self.win = self.note = None
