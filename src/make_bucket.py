"""블렌더에서 양동이를 만들고 USD로 내보내기
실행: python src/make_bucket.py
(블렌더 패키지 bpy는 파이썬 3.13에서 돌아가요)"""
import bpy
from farm_assets import clear, bucket


def steel():
    """양철 재질: 색, 거칠기, 금속 여부"""
    m = bpy.data.materials.new('Steel')
    m.use_nodes = True
    n = m.node_tree.nodes['Principled BSDF']
    n.inputs['Base Color'].default_value = (
        .62, .65, .67, 1)
    n.inputs['Roughness'].default_value = .35
    n.inputs['Metallic'].default_value = .95
    return m


def export(path, **how):
    bpy.ops.wm.usd_export(
        filepath=path,
        root_prim_path='/Bucket',
        export_materials=True, **how)


if __name__ == '__main__':
    clear()                    # 빈 장면
    b = bucket('Look')         # 점과 면
    b.data.materials.append(steel())

    # 올바른 저장: 1이 1미터, 위쪽은 Z
    export('usd/bucket_look.usda')

    # 일부러 틀린 저장 두 개
    export('usd/bucket_cm.usda',
           convert_scene_units='CENTIMETERS')
    export('usd/bucket_y.usda',
           convert_orientation=True)
