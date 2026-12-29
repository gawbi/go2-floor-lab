"""블렌더로 농장 물건 만들기 (점과 면부터)
블렌더 파이썬: pip install bpy"""
import math
import random
import bpy


def ring(r, z, sides=48):
    """반지름 r, 높이 z의 동그라미 위 점들"""
    a = [2 * math.pi * i / sides
         for i in range(sides)]
    return [(r * math.cos(t), r * math.sin(t), z)
            for t in a]


def skin(rings, sides=48):
    """동그라미들을 위아래로 이어 면 만들기"""
    faces = []
    for k in range(len(rings) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            a, b = k * sides, (k + 1) * sides
            faces.append((a+i, a+j, b+j, b+i))
    return faces


def new(name, points, faces):
    """점 목록 + 면 목록 -> 블렌더 물체"""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(thing)
    return thing


def bucket(name='Bucket', r=.13, h=.28,
           flare=1.25, thick=.004):
    """양동이: 바깥벽 두 줄, 안쪽벽 두 줄"""
    R = r * flare
    lines = [(r, 0), (R, h),
             (R - thick, h), (r - thick, thick)]
    rings = [ring(a, z) for a, z in lines]
    faces = skin(rings)
    n = 48
    faces.append(tuple(range(n))[::-1])   # 밑면
    faces.append(tuple(range(3*n, 4*n)))  # 안쪽 바닥
    points = [p for one in rings for p in one]
    return new(name, points, faces)


def box(name, size, at=(0, 0, 0), bevel=.004):
    """모서리를 살짝 깎은 나무판"""
    x, y, z = (s / 2 for s in size)
    p = [(sx * x, sy * y, sz * z)
         for sx in (-1, 1) for sy in (-1, 1)
         for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
         (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    b = new(name, p, f)
    b.location = at
    if bevel:
        m = b.modifiers.new('깎기', 'BEVEL')
        m.width, m.segments = bevel, 2
    return b


def join(name, parts):
    """여러 조각을 물체 하나로"""
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    parts[0].name = name
    return parts[0]


def crate(name='Crate', w=.42, d=.30, h=.24,
          slats=3):
    """나무 상자: 기둥 네 개에 판자 붙이기"""
    t, g = .012, .018
    s = (h - g * (slats - 1)) / slats
    parts = [box('p', (.03, .03, h), (sx * (w/2 - .03),
                 sy * (d/2 - .03), h/2))
             for sx in (-1, 1) for sy in (-1, 1)]
    for k in range(slats):
        z = s/2 + k * (s + g)
        for sy in (-1, 1):
            parts.append(box('p', (w, t, s),
                             (0, sy * (d/2 - .009), z)))
        for sx in (-1, 1):
            parts.append(box('p', (t, d - .03, s),
                             (sx * (w/2 - .009), 0, z)))
    for k in range(4):
        y = (k - 1.5) * d / 4.2
        parts.append(box('p', (w - .03, d/4.8, t),
                         (0, y, t/2 + .002)))
    return join(name, parts)


def stone(name='Stone', size=.12, seed=0):
    """돌: 공을 울퉁불퉁하게"""
    rng = random.Random(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=4, radius=size)
    s = bpy.context.object
    s.name = name
    tex = bpy.data.textures.new(name, 'CLOUDS')
    tex.noise_scale = size * 1.1
    m = s.modifiers.new('울퉁불퉁', 'DISPLACE')
    m.texture, m.strength = tex, size * .55
    m.texture_coords = 'GLOBAL'
    s.location = [rng.uniform(-9, 9) for _ in 'xyz']
    bpy.context.view_layer.update()
    bpy.ops.object.convert(target='MESH')
    s.scale = (1, rng.uniform(.7, .95),
               rng.uniform(.5, .7))
    s.rotation_euler[2] = rng.uniform(0, 6)
    s.location = (0, 0, 0)
    return s


def clear():
    """블렌더가 처음에 주는 상자, 전등 지우기"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
