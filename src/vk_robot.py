"""Go2를 Vulkan으로 그리기 (wgpu라는 도구로)
실행: python src/vk_robot.py  -> vk_robot.png"""
import time
import imageio.v2 as imageio
import numpy as np
import wgpu
from draw_robot import triangles, camera, W, H

SHADER = '''
struct Out {
  @builtin(position) pos: vec4f,
  @location(0) normal: vec3f,
};
@group(0) @binding(0)
var<uniform> cam: mat4x4f;

// 점마다 한 번: 화면의 어디에 찍히나
@vertex fn vs(@location(0) p: vec3f,
              @location(1) n: vec3f) -> Out {
  var o: Out;
  o.pos = cam * vec4f(p, 1);
  o.normal = n;
  return o;
}

// 화소마다 한 번: 무슨 색인가
@fragment fn fs(o: Out) -> @location(0) vec4f {
  let sun = normalize(vec3f(-.45, -.5, .62));
  let n = normalize(o.normal);
  let light = .3 + .7 * max(dot(n, sun), 0);
  return vec4f(vec3f(.9) * light, 1);
}'''


def view():
    """카메라를 4x4 표 하나로"""
    eye, right, up, front, wide = camera(
        np.array([.03, 0, .2]), 1.9, 60, -16)
    near, far = .1, 10
    a = far / (far - near)
    R = np.stack([right / (wide * W / H),
                  up / wide, front * a, front])
    M = np.zeros((4, 4), 'f4')
    M[:, :3] = R
    M[:, 3] = -R @ eye
    M[2, 3] -= near * a
    return np.ascontiguousarray(M.T)


def main():
    tri = triangles().astype('f4')
    n = np.cross(tri[:, 1] - tri[:, 0],
                 tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    data = np.concatenate(
        [tri, np.repeat(n[:, None], 3, 1)], 2,
        dtype='f4')

    card = wgpu.gpu.request_adapter_sync()
    print('장치:', card.info['device'],
          '/', card.info['backend_type'])
    dev = card.request_device_sync()
    points = dev.create_buffer_with_data(
        data=data, usage='VERTEX')
    cam = dev.create_buffer_with_data(
        data=view(), usage='UNIFORM')
    code = dev.create_shader_module(code=SHADER)

    pipe = dev.create_render_pipeline(
        layout='auto',
        vertex=dict(
            module=code, entry_point='vs',
            buffers=[dict(
                array_stride=24, step_mode='vertex',
                attributes=[
                    dict(format='float32x3', offset=0,
                         shader_location=0),
                    dict(format='float32x3', offset=12,
                         shader_location=1)])]),
        primitive=dict(topology='triangle-list'),
        depth_stencil=dict(
            format='depth32float',
            depth_write_enabled=True,
            depth_compare='less'),
        multisample=dict(count=4),
        fragment=dict(
            module=code, entry_point='fs',
            targets=[dict(format='rgba8unorm')]))
    group = dev.create_bind_group(
        layout=pipe.get_bind_group_layout(0),
        entries=[dict(binding=0,
                      resource=dict(buffer=cam))])

    def sheet(fmt, samples, use):
        return dev.create_texture(
            size=(W, H, 1), format=fmt,
            sample_count=samples, usage=use)
    color = sheet('rgba8unorm', 4, 'RENDER_ATTACHMENT')
    depth = sheet('depth32float', 4,
                  'RENDER_ATTACHMENT')
    out = sheet('rgba8unorm', 1,
                'RENDER_ATTACHMENT|COPY_SRC')

    t = time.perf_counter()
    order = dev.create_command_encoder()
    p = order.begin_render_pass(
        color_attachments=[dict(
            view=color.create_view(),
            resolve_target=out.create_view(),
            clear_value=(.94, .94, .93, 1),
            load_op='clear', store_op='discard')],
        depth_stencil_attachment=dict(
            view=depth.create_view(),
            depth_clear_value=1,
            depth_load_op='clear',
            depth_store_op='discard'))
    p.set_pipeline(pipe)
    p.set_bind_group(0, group)
    p.set_vertex_buffer(0, points)
    p.draw(len(tri) * 3)
    p.end()
    dev.queue.submit([order.finish()])
    img = dev.queue.read_texture(
        dict(texture=out),
        dict(bytes_per_row=W * 4), (W, H, 1))
    t = time.perf_counter() - t
    img = np.frombuffer(img, 'u1').reshape(H, W, 4)
    imageio.imwrite('vk_robot.png', img[..., :3])
    print(f'삼각형 {len(tri):,}개, {1000 * t:.0f} ms')


if __name__ == '__main__':
    main()
