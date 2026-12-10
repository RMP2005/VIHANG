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


def ball(name, origin, scale, material, parent):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=12)
    obj = bpy.context.object
    obj.name = name
    obj.parent = parent
    obj.location = origin
    obj.scale = scale
    obj.data.materials.append(material)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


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


def plumage(parent, pigments):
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
    obj=bpy.data.objects.new("Continuous feathered silhouette",mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent=parent
    for pigment in pigments:
        mesh.materials.append(pigment)
    for r in range(len(rings)-1):
        for i in range(sectors):
            upper = sin((i+.5)*2*pi/sectors) > .3
            face=mesh.polygons[r*sectors+i]
            face.material_index = (3 if r >= 6 else 0) if upper else (2 if r >= 5 else 1)
            face.use_smooth=True
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = pivot("Asian Green Bee-eater", (0,0,0))
    green = pigment("Leaf green upperparts", (.18,.32,.029))
    olive = pigment("Olive flight coverts",(.12,.255,.045))
    lime = pigment("Yellow green body",(.29,.47,.048))
    teal = pigment("Turquoise throat",(.025,.32,.25))
    crown = pigment("Ochre green crown",(.37,.31,.055))
    ink = pigment("Dark plumage",(.023,.028,.016))
    ochre = pigment("Ochre primaries",(.56,.34,.105))
    iris = pigment("Warm iris",(.38,.10,.021))
    plumage(root, [green, lime, teal, crown])
    bill(root,ink)
    for side in (-1,1):
        ball("Dark eye stripe", (side*.143,.586,.119), (.023,.154,.026), ink, root)
        ball("Eye", (side*.156,.587,.138), (.012,.025,.024), ink, root)
        ball("Iris", (side*.165,.596,.138), (.006,.009,.011), iris, root)
    for i in range(-3,4):
        vane("Tail feather", (i*.022,-.42,.02), (i*.061,-1.03 + abs(i)*.063,-.049), .044, [olive,ink],root)
    for side in (-1,1):
        vane("Central tail streamer", (side*.025,-.58,.035),(side*.058,-1.50,-.08),.012,[olive,ink],root)
        shoulder=pivot("Left shoulder" if side < 0 else "Right shoulder",(side*.127,.035,.055),root)
        wrist=pivot("Left wrist" if side < 0 else "Right wrist",(side*.64,.041,-.022),shoulder)
        ball("Feathered wing root", (side*.28,-.06,0), (.381,.235,.061), green, shoulder)
        for i in range(9):
            vane("Secondary feather", (side*(.08+i*.068),.039,-.01),
                 (side*(.16+i*.075),-.47+i*.013,-.07), .056, [ochre,ink], shoulder)
            vane("Secondary covert", (side*(.06+i*.070),.15,.021),
                 (side*(.17+i*.07),-.24+i*.012,.008), .056, [olive,green], shoulder)
        for i in range(10):
            vane("Primary feather", (side*(i*.021-.025),.065-i*.023,0),
                 (side*(.98-i*.039),.035-i*.055,-.103), .053-i*.0012, [ochre,ink], wrist)
        for frame, lift, sweep, flex in [(1,.12,0,.04),(4,.88,-.12,-.31),(7,.10,-.24,-.18),
                                         (10,-.69,.07,.25),(13,-.24,.12,.14),(16,.12,0,.04)]:
            shoulder.rotation_euler=(0,-side*lift,side*sweep)
            shoulder.keyframe_insert(data_path="rotation_euler",frame=frame)
            wrist.rotation_euler=(0,-side*flex,side*sweep*.42)
            wrist.keyframe_insert(data_path="rotation_euler",frame=frame)
    scene=bpy.context.scene
    scene.frame_start=1
    scene.frame_end=16
    scene.render.fps=30
    scene.frame_set(1)
    out=ROOT/"blender/renders"
    out.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"bee-eater-flight.blend"))
    bpy.ops.export_scene.gltf(filepath=str(ROOT/"frontend/public/flight/bee-eater.glb"),export_format="GLB",
                              export_animation_mode="SCENE",export_animations=True,export_texcoords=False)


if __name__=="__main__":
    main()
