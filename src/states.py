"""로봇의 상태 기계: 아무 데서나 아무 데로 못 간다
실행: python src/states.py"""

NEXT = {
    '눕기': {'서기'},
    '서기': {'걷기', '눕기'},
    '걷기': {'서기', '멈춤'},
    '멈춤': {'눕기'},              # 사람이 확인해야 풀린다
}


class Dog:
    def __init__(self):
        self.now = '눕기'

    def ask(self, want):
        """사람의 부탁. 갈 수 있는 곳만 간다"""
        ok = want in NEXT[self.now]
        if ok:
            self.now = want
        return ok

    def feel(self, gap, tilt):
        """매 순간 검사: 끊겼거나 기울면 무조건 멈춤"""
        if self.now == '걷기' and (gap > .1 or tilt > 30):
            self.now = '멈춤'


if __name__ == '__main__':
    dog = Dog()
    story = [('걷기', 0, 0), ('서기', 0, 0), ('걷기', 0, 0),
             (None, .15, 0), ('걷기', 0, 0), ('눕기', 0, 0),
             ('서기', 0, 0)]
    for want, gap, tilt in story:
        was = dog.now
        dog.feel(gap, tilt)
        if want:
            ok = '좋아' if dog.ask(want) else '안 돼'
            print(f'{was}에서 "{want}" 시키기 -> {ok}, 지금 {dog.now}')
        else:
            print(f'{was}에서 {gap}초 끊김 -> 저절로 {dog.now}')
