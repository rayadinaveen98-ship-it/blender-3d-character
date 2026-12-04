"""G0 only: verify actual Blender rendering and .blend save; not character art."""
import json
import sys
import platform
from pathlib import Path
import bpy
from mathutils import Vector


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def main():
    out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    report = {'gate': 'G0', 'purpose': 'Environment smoke test, not character art',
              'blender_version': bpy.app.version_string, 'platform': platform.platform(), 'status': 'FAIL'}
    try:
        if bpy.app.version < (4, 5, 0):
            raise RuntimeError('Blender 4.5 or newer required for this bootstrap.')
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'CPU'
        scene.cycles.samples = 16
        scene.render.resolution_x = 512
        scene.render.resolution_y = 512
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = 'PNG'
        scene.world = bpy.data.worlds.new('G0 Neutral World')
        scene.world.use_nodes = True
        scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value = 0.25
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(0,0,1.05))
        sphere = bpy.context.object
        sphere.name = 'G0 diagnostic sphere — NOT CHARACTER'
        for poly in sphere.data.polygons:
            poly.use_smooth = True
        bpy.ops.mesh.primitive_plane_add(size=200)
        for name, loc, energy, size in [('Key', (3,-4,5), 650, 4), ('Fill',(-3,-1,3), 250, 3), ('Rim',(1,4,4), 500, 3)]:
            light = bpy.data.lights.new(name, 'AREA')
            light.energy, light.size = energy, size
            obj = bpy.data.objects.new(name, light)
            scene.collection.objects.link(obj)
            obj.location = loc
            aim(obj, (0,0,1))
        cam = bpy.data.cameras.new('G0 Camera')
        obj = bpy.data.objects.new('G0 Camera', cam)
        scene.collection.objects.link(obj)
        obj.location = (3,-6,3)
        aim(obj, (0,0,1))
        cam.lens = 58
        scene.camera = obj
        scene.render.filepath = str(out / 'smoke.png')
        bpy.ops.wm.save_as_mainfile(filepath=str(out / 'smoke.blend'))
        bpy.ops.render.render(write_still=True)
        for name in ('smoke.blend', 'smoke.png'):
            if not (out / name).is_file() or (out / name).stat().st_size == 0:
                raise RuntimeError(f'Missing or empty output: {name}')
        report.update(status='PASS', renderer='Cycles CPU', outputs=['smoke.blend', 'smoke.png'], visual_approval='PENDING')
    except Exception as exc:
        report['error'] = str(exc)
        raise
    finally:
        (out / 'report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
