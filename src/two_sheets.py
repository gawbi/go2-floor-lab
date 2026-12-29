"""물이 오른쪽으로 한 칸씩 흐른다. 종이 한 장이냐, 두 장이냐
실행: python src/two_sheets.py"""
import numpy as np

N, STEPS = 64, 14


def shape():
    """갈색 흙 위에 파란 웅덩이 세 개"""
    y, x = np.mgrid[:N, :N]
    u = np.zeros((N, N))
    for cy, cx, r in ((16, 12, 8), (34, 20, 11), (52, 10, 6)):
        u[np.hypot(y - cy, x - cx) < r] = 1
    return u


def one_sheet(u, rng):
    """읽던 종이에 바로 쓰기. 일꾼들은 아무 순서로나 일한다"""
    for row in u:
        for x in rng.permutation(np.arange(1, N)):
            row[x] = row[x - 1]      # 벌써 바뀐 칸일 수도 있다
    return u


def two_sheets(u, rng):
    """읽는 종이 u는 그대로 두고, 새 종이에 쓴다"""
    new = u.copy()
    for x in rng.permutation(np.arange(1, N)):
        new[:, x] = u[:, x - 1]
    return new


def look(u):
    img = np.where(u[..., None] > .5, [.16, .40, .74], [.74, .60, .45])
    return np.repeat(np.repeat(img, 8, 0), 8, 1)


if __name__ == '__main__':
    out, rng = dict(start=look(shape())), np.random.default_rng(3)
    right = np.zeros((N, N))
    right[:, STEPS:] = shape()[:, :-STEPS]
    for name, step in (('one', one_sheet), ('two', two_sheets)):
        u = shape()
        for _ in range(STEPS):
            u = step(u, rng)
        out[name] = look(u)
        print(f'종이 {name}: 틀린 칸 {100 * (u != right).mean():.0f}%')
    a = [5, 0, 0, 0, 0]
    for i in range(1, 5):
        a[i] = a[i - 1]
    print('한 장에 차례로 베끼면:', a)
    np.savez('results/two_sheets.npz', **out)
