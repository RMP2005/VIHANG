"""Export the woodland blockout as a small web preview, separate from its editable scene."""

from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "frontend/public/habitat"


def main():
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "blender/renders/habitat-blockout.blend"))
    DESTINATION.mkdir(parents=True, exist_ok=True)
    meshes = [obj for obj in bpy.context.scene.objects if obj.type in {"MESH", "CURVE"}]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    bpy.context.object.name = "Western Ghats woodland edge"
    bpy.ops.export_scene.gltf(
        filepath=str(DESTINATION / "woodland.glb"), export_format="GLB",
        use_selection=True, export_animations=False, export_texcoords=False,
        export_cameras=False, export_lights=False,
        export_meshopt_compression_enable=True,
    )
    picture = bpy.data.images.load(str(ROOT / "blender/renders/habitat-blockout.png"), check_existing=True)
    scene = bpy.context.scene
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 86
    picture.save_render(str(DESTINATION / "woodland.webp"), scene=scene)


if __name__ == "__main__":
    main()
