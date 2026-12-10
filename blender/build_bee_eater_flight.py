"""Build and export the original VIHANG bee-eater flight rig."""

from math import cos, pi, sin
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]


def pigment(name, rgb):
    value = bpy.data.materials.new(name)
    value.diffuse_color = (*rgb, 1)
    value.use_nodes = True
    shader = next(node for node in value.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = .73
    return value


def pivot(name, position, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = position
    return obj


def vane(name, root, tip, width, colors, parent):
    start, end = Vector(root), Vector(tip)
    direction = end - start
    cross = Vector((-direction.y, direction.x, 0)).normalized()
    vertices = []
    for i in range(8):
        t = i / 7
        axis = start.lerp(end, t)
        axis.z += sin(pi*t) * width * .6
        breadth = width * (.13 if i in (0, 7) else sin(pi * t ** .88) ** .63)
        vertices.extend((axis - cross * breadth, axis + Vector((0, 0, breadth*.34)), axis + cross * breadth))
    polygons = []
    for i in range(7):
        j = i * 3
        polygons.extend(((j, j+3, j+4, j+1), (j+1, j+4, j+5, j+2)))
    geometry = bpy.data.meshes.new(name)
    geometry.from_pydata(vertices, [], polygons)
    geometry.update()
    obj = bpy.data.objects.new(name, geometry)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    for material in colors:
        obj.data.materials.append(material)
    for index, face in enumerate(geometry.polygons):
        face.material_index = int(index >= 10 and len(colors) > 1)
        face.use_smooth = True


def bill(parent, ink):
    vertices, faces = [], []
    for y, z, width in [(.72, .135, .066), (.88, .12, .044), (1.02, .094, .026), (1.18, .046, .002)]:
        for i in range(8):
            angle = i*pi/4
            vertices.append((width*cos(angle),y,z+width*.63*sin(angle)))
    for ring in range(3):
        for i in range(8):
            a = ring*8+i
            b = ring*8+(i+1)%8
            faces.append((a,b,b+8,a+8))
    obj=bpy.data.objects.new("Decurved bill",bpy.data.meshes.new("Decurved bill"))
    obj.data.from_pydata(vertices,[],faces)
    bpy.context.collection.objects.link(obj)
    obj.parent=parent
    obj.data.materials.append(ink)


def plumage(parent, photograph):
    rings = [(-.65,-.006,.049,.058),(-.54,.005,.106,.104),(-.36,.008,.154,.16),
             (-.12,.005,.182,.181),(.10,.014,.183,.174),(.25,.029,.151,.146),
             (.39,.070,.151,.147),(.51,.104,.166,.156),(.62,.116,.152,.133),
             (.72,.123,.106,.09),(.79,.12,.052,.045)]
    sectors = 24
    vertices = [(x*cos(i*2*pi/sectors), y, z+h*sin(i*2*pi/sectors))
                for y,z,x,h in rings for i in range(sectors)]
    faces = []
    for r in range(len(rings)-1):
        for i in range(sectors):
            a=r*sectors+i
            b=r*sectors+(i+1)%sectors
            faces.append((a,b,b+sectors,a+sectors))
    faces.extend([tuple(range(sectors-1,-1,-1)),tuple(range(len(vertices)-sectors,len(vertices)))])
    mesh=bpy.data.meshes.new("Continuous feathered silhouette")
    mesh.from_pydata(vertices,[],faces)
    # Side-view landmarks follow the tail base, torso, forehead and bill root.
    profile = [(1111,546,570),(1074,536,582),(1018,530,589),(958,524,596),
               (899,517,604),(845,507,602),(801,499,599),(751,500,590),
               (711,512,572),(680,524,553),(662,531,542)]
    uv = mesh.uv_layers.new(name="Photographic plumage")
    for loop in mesh.loops:
        ring, sector = divmod(loop.vertex_index, sectors)
        x, top, bottom = profile[ring]
        vertical = (1-sin(sector*2*pi/sectors))/2
        uv.data[loop.index].uv = (x/1800, 1-(top+(bottom-top)*vertical)/1200)
    obj=bpy.data.objects.new("Continuous feathered silhouette",mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent=parent
    mesh.materials.append(photograph)
    for face in mesh.polygons:
        face.use_smooth=True
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def photo_plumage():
    feather_image = bpy.data.images.load(str(ROOT / "frontend/public/flight/real-bee-eater.webp"))
    feather_image.pack()
    material = pigment("Flight photograph · Hari K Patibanda · CC BY 2.0", (.4, .24, .08))
    texture = material.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = feather_image
    shader = next(node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    material.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    return material


def wing_surface(parent, side, stations, material):
    """Make a smoothly cambered wing panel with a photo projection of its feather fan."""
    points, coordinates, faces = [], [], []
    for span, front, rear, leading_uv, trailing_uv in stations:
        for column in range(7):
            t = column / 6
            points.append((side * span, front + (rear-front)*t, .041*sin(t*pi) - span*.09))
            x = leading_uv[0] + (trailing_uv[0]-leading_uv[0])*t
            y = leading_uv[1] + (trailing_uv[1]-leading_uv[1])*t
            coordinates.append((x/1800,1-y/1200))
    for row in range(len(stations)-1):
        for col in range(6):
            i = row*7+col
            face = (i,i+7,i+8,i+1)
            faces.append(face if side > 0 else face[::-1])
    mesh = bpy.data.meshes.new("Cambered feather fan")
    mesh.from_pydata(points, [], faces)
    uv = mesh.uv_layers.new(name="Flight photograph")
    for loop in mesh.loops:
        uv.data[loop.index].uv = coordinates[loop.vertex_index]
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    mesh.materials.append(material)
    obj = bpy.data.objects.new("Cambered feather fan", mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = pivot("Asian Green Bee-eater", (0,0,0))
    green = pigment("Leaf green upperparts", (.18,.32,.029))
    olive = pigment("Olive flight coverts",(.12,.255,.045))
    ink = pigment("Dark plumage",(.023,.028,.016))
    feathering = photo_plumage()
    plumage(root, feathering)
    bill(root,ink)
    for i in range(-3,4):
        vane("Tail feather", (i*.022,-.42,.02), (i*.061,-1.03 + abs(i)*.063,-.049), .044, [green,olive],root)
    for side in (-1,1):
        vane("Central tail streamer", (side*.025,-.58,.035),(side*.058,-1.50,-.08),.012,[olive,ink],root)
        shoulder=pivot("Left shoulder" if side < 0 else "Right shoulder",(side*.127,.035,.055),root)
        wrist=pivot("Left wrist" if side < 0 else "Right wrist",(side*.56,0,-.048),shoulder)
        wing_surface(shoulder, side, [
            (0,.244,-.215,(855,563),(1000,570)),
            (.25,.230,-.42,(781,612),(1054,617)),
            (.44,.131,-.51,(782,664),(1054,680)),
            (.59,.067,-.535,(792,702),(1031,731)),
        ], feathering)
        wing_surface(wrist, side, [
            (-.022,.090,-.527,(791,700),(1033,728)),
            (.23,-.012,-.56,(824,766),(993,788)),
            (.46,-.155,-.54,(858,829),(945,836)),
            (.632,-.318,-.355,(884,861),(904,864)),
        ], feathering)
        for frame, lift, sweep, flex in [(1,.07,-.08,.03),(4,.92,-.28,-.29),(7,.10,-.14,-.12),
                                         (10,-.67,.13,.18),(13,-.33,-.015,.17),(16,.07,-.08,.03)]:
            shoulder.rotation_euler=(0,-side*lift,side*sweep)
            shoulder.keyframe_insert(data_path="rotation_euler",frame=frame)
            wrist.rotation_euler=(0,-side*flex,side*sweep*.42)
            wrist.keyframe_insert(data_path="rotation_euler",frame=frame)
    scene=bpy.context.scene
    scene.frame_start=1
    scene.frame_end=16
    scene.render.fps=30
    scene.frame_set(1)
    reference_collection = bpy.data.collections.new("Wildlife photographs · modeling reference")
    scene.collection.children.link(reference_collection)
    reference_path = ROOT / "assets/source/bee-eater/takeoff.jpg"
    if reference_path.is_file():
        reference = bpy.data.images.load(str(reference_path))
        reference.pack()
        guide = bpy.data.objects.new("Takeoff reference · Dhruvaraj S · CC BY 2.0", None)
        guide.empty_display_type = "IMAGE"
        guide.data = reference
        guide.empty_display_size = 4
        guide.location = (3,0,0)
        guide.hide_render = True
        reference_collection.objects.link(guide)
    out=ROOT/"blender/renders"
    out.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"bee-eater-flight.blend"))
    bpy.ops.object.select_all(action="DESELECT")
    for obj in scene.objects:
        if obj not in reference_collection.objects[:]:
            obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(ROOT/"frontend/public/flight/bee-eater.glb"),export_format="GLB",
                              use_selection=True, export_animation_mode="SCENE", export_animations=True,
                              export_image_format="WEBP", export_texcoords=True)


if __name__=="__main__":
    main()
