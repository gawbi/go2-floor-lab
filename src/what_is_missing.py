"""내 가짜 그림에 뭐가 빠졌을까? 진짜 쪽 그림과 숫자로 비교
실행: python src/what_is_missing.py (1분쯤)"""
import numpy as np
from fake_eyes import album, ALL


def numbers(X):
    """그림 묶음을 숫자 넷으로 (가운데 값)"""
    x = X.astype('f4') / 255
    big, small = x.max(3), x.min(3)
    gray = x.mean(3)
    vivid = (big - small) / (big + .02)              # 얼마나 알록달록
    rough = np.abs(np.diff(gray, axis=2)).mean((1, 2))  # 잔무늬
    dark = (gray < .5 * np.median(gray, (1, 2))[:, None, None]
            ).mean((1, 2))                           # 그늘진 넓이
    return [100 * float(np.median(v)) for v in
            (vivid.mean((1, 2)), gray.std((1, 2)), rough, dark)]


if __name__ == '__main__':
    z = np.load('data/soil_photos.npz')
    real = z['image'].reshape(
        -1, 64, 2, 64, 2, 3).mean((2, 4)).astype('u1')
    rows = [numbers(real)]
    print('                    알록달록  밝기 차이  잔무늬  그늘')
    show = lambda n, r: print(f'{n:14s}', *(f'{v:8.1f}' for v in r))
    show('진짜 쪽 흙바닥', rows[0])
    for name, k in (('안 흔듦', 0), ('색, 빛, 방해꾼', 3),
                    ('+ 칙칙함, 그림자', 5), ('+ 무늬', 6)):
        rows.append(numbers(album(300, ALL[:k], 7)[0]))
        show(name, rows[-1])
    np.savez('results/what_is_missing.npz', rows=np.array(rows))
