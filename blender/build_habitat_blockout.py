"""Build the local VIHANG woodland-edge blockout in a fresh Blender scene."""

from math import cos, sin, pi
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

rng = Random(24)
OUTPUT = Path(__file__).resolve().parent / "renders"


def material(name, color, roughness):
    surface = bpy.data.materials.new(name)
    surface.diffuse_color = (*color, 1)
    surface.use_nodes = True
    shader = next(node for node in surface.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    return surface, shader


def mesh(name, vertices, faces, surfaces):
    geometry = bpy.data.meshes.new(name)
    geometry.from_pydata(vertices, [], faces)
    geometry.update()
    obj = bpy.data.objects.new(name, geometry)
    bpy.context.collection.objects.link(obj)
    for surface in surfaces:
        geometry.materials.append(surface)
    return obj


def center(y):
    return 2.7 * sin((y + 3) * .113) - 1.0 + .65 * sin(y * .27)


def half_width(y):
    return 2.0 + .45 * cos(y * .14) + .24 * sin(y * .34)


def height(x, y):
    bank = abs(x - center(y)) - half_width(y)
    relief = sin(x * .78 + y * .28) * .13 + cos(x * .42 - y * .62) * .1
    return min(bank - 0.1, .2 + .16 * max(0, bank)) + relief


def make_terrain(surfaces):
    steps_x, steps_y = 97, 101
    points = []
    for row in range(steps_y):
        y = -21 + row * .58
        for col in range(steps_x):
            x = -26 + col * .54
            points.append((x, y, height(x, y)))
    faces, materials = [], []
    for row in range(steps_y - 1):
        for col in range(steps_x - 1):
            index = row * steps_x + col
            faces.append((index, index + 1, index + steps_x + 1, index + steps_x))
            x, y, z = points[index]
            near_bank = abs(x - center(y)) - half_width(y) < .8
            clearing = ((x - 5.6) / 4.6) ** 2 + ((y - 2.1) / 5.8) ** 2 < 1
            materials.append(1 if near_bank else 2 if clearing else 0)
    ground = mesh("Woodland, bank and clearing", points, faces, surfaces)
    for polygon, index in zip(ground.data.polygons, materials):
        polygon.material_index = index
        polygon.use_smooth = True


def branch(name, points, radii, bark):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 3
    data.bevel_depth = 1
    data.bevel_resolution = 1
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for knot, location, radius in zip(spline.bezier_points, points, radii):
        knot.co = location
        knot.radius = radius
        knot.handle_left_type = knot.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(bark)


def leaf_clusters(name, crowns, surfaces):
    points, faces = [], []
    for location, spread, count, leaf_size in crowns:
        for _ in range(count):
            azimuth = rng.uniform(0, 2 * pi)
            dx, dy = cos(azimuth), sin(azimuth)
            radius = spread * rng.random() ** .5
            x = location[0] + radius * dx
            y = location[1] + radius * dy
            z = location[2] + rng.uniform(-.5, .55) * spread * (1 - radius / (2 * spread))
            length = rng.uniform(.45, 1.25) * leaf_size
            width = length * rng.uniform(.22, .39)
            tilt = rng.uniform(-.6, .55) * length
            start = len(points)
            points.extend([
                (x, y, z),
                (x + dx * length * .45 - dy * width, y + dy * length * .45 + dx * width, z + tilt * .45),
                (x + dx * length * .48, y + dy * length * .48, z + tilt * .55 + width * .27),
                (x + dx * length, y + dy * length, z + tilt),
                (x + dx * length * .45 + dy * width, y + dy * length * .45 - dx * width, z + tilt * .45),
            ])
            faces.extend([(start, start + 2, start + 1), (start + 1, start + 2, start + 3),
                          (start, start + 4, start + 2), (start + 4, start + 3, start + 2)])
    leaves = mesh(name, points, faces, surfaces)
    for index in range(0, len(leaves.data.polygons), 4):
        color = rng.randrange(len(surfaces))
        for polygon in leaves.data.polygons[index:index + 4]:
            polygon.material_index = color


def make_vegetation(bark, canopy, understory):
    crowns, low_crowns = [], []
    anchors = [(-6.7, -5.5), (10.8, -5.2), (-6.7, 1), (10.3, 4.9), (-5.7, 9.3)]
    anchors.extend((rng.uniform(-23, 23), rng.uniform(-5, 34)) for _ in range(69))
    for x, y in anchors:
        if abs(x - center(y)) < half_width(y) + 1 or (0.8 < x < 10 and -8 < y < 9):
            continue
        z = height(x, y)
        tree_height = rng.uniform(5.8, 11.2)
        lean_x, lean_y = rng.uniform(-.56, .56), rng.uniform(-.56, .56)
        branch("Broadleaf trunk", [(x, y, z), (x - lean_x * .4, y, z + tree_height * .46),
                                  (x + lean_x, y + lean_y, z + tree_height)],
               [.27 + tree_height * .023, .19, .045], bark)
        for index in range(5):
            direction = index * 2 * pi / 5 + rng.uniform(-.48, .48)
            dx, dy = cos(direction), sin(direction)
            spread = rng.uniform(1.25, 2.65)
            tip = (x + lean_x + spread * dx, y + lean_y + spread * dy, z + tree_height * rng.uniform(.75, .98))
            branch("Canopy branch", [(x, y, z + tree_height * .55),
                                    (x + spread * .52 * dx, y + spread * .52 * dy, z + tree_height * .76),
                                    tip], [.15, .085, .018], bark)
            crowns.append((tip, spread, 64, rng.uniform(.38, .73)))
        crowns.append(((x + lean_x, y + lean_y, z + tree_height), 1.9, 70, .66))
    for _ in range(210):
        x, y = rng.uniform(-17, 17), rng.uniform(-12, 29)
        if abs(x - center(y)) - half_width(y) < .28 or ((x - 5.2) / 4) ** 2 + ((y - 1.3) / 5) ** 2 < 1:
            continue
        low_crowns.append(((x, y, height(x, y) + .31), rng.uniform(.3, .9), 11, .36))
    leaf_clusters("Overlapping broadleaf crowns", crowns, canopy)
    leaf_clusters("Riparian groundcover", low_crowns, understory)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUTPUT.mkdir(exist_ok=True)
    loam = material("Forest loam", (.061, .049, .026), .94)[0]
    bank = material("Silt and clay bank", (.14, .102, .062), .9)[0]
    clearing = material("Leaf-litter clearing", (.23, .159, .075), .92)[0]
    bark = material("Bark", (.097, .073, .043), .95)[0]
    moss = material("Wet rounded stone", (.11, .13, .099), .75)[0]
    canopy = [material("Canopy green " + str(i), color, .67)[0] for i, color in enumerate(
        [(.043, .136, .052), (.081, .196, .068), (.125, .249, .087), (.198, .273, .082)])]
    water, shader = material("Slow riparian water", (.049, .112, .087), .25)
    shader.inputs["Coat Weight"].default_value = .42
    noise = water.node_tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 30
    bump = water.node_tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .19
    bump.inputs["Distance"].default_value = .055
    water.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    water.node_tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])

    make_terrain([loam, bank, clearing])
    water_vertices = []
    for y in range(-23, 42):
        water_vertices.extend([(center(y) - half_width(y) - .88, y, .05),
                               (center(y) + half_width(y) + .88, y, .05)])
    mesh("Stream surface", water_vertices, [(index, index + 1, index + 3, index + 2)
                                           for index in range(0, len(water_vertices) - 2, 2)], [water])
    make_vegetation(bark, canopy, canopy[:3])
    for _ in range(51):
        y = rng.uniform(-15, 30)
        x = center(y) + rng.choice((-1, 1)) * (half_width(y) + rng.uniform(-.4, .95))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, location=(x, y, max(.0, height(x, y))))
        rock = bpy.context.object
        rock.name = "Bank stone"
        radius = rng.uniform(.10, .67)
        rock.scale = (radius, radius * rng.uniform(.65, 1.5), radius * rng.uniform(.34, .78))
        rock.rotation_euler.z = rng.uniform(0, pi)
        rock.data.materials.append(moss)
        for polygon in rock.data.polygons:
            polygon.use_smooth = True
    branch("Kingfisher perch", [(-3.7, .79, .85), (-1.6, 1.21, 1.3), (.35, 1.35, 1.53)],
           [.18, .105, .035], bark)
    for name, point in [
        ("Indian Peafowl · clearing and walk", (5.0, 1.0, height(5.0, 1.0) + .04)),
        ("Common Kingfisher · perch and take-off", (.09, 1.34, 1.57)),
        ("Asian Green Bee-eater · open foraging flight", (3.2, 9.0, 3.5)),
    ]:
        marker = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(marker)
        marker.location = point
        marker.empty_display_size = .42

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.world = bpy.data.worlds.new("Late-afternoon ambient light")
    scene.world.use_nodes = True
    background = next(node for node in scene.world.node_tree.nodes if node.type == "BACKGROUND")
    background.inputs[0].default_value = (.39, .48, .55, 1)
    background.inputs[1].default_value = .6
    bpy.ops.object.light_add(type="SUN", rotation=(.67, -.53, -.45))
    sun = bpy.context.object
    sun.data.energy = 2.0
    sun.data.angle = .12
    sun.data.color = (1.0, .88, .72)
    bpy.ops.object.camera_add(location=(10.7, -16.7, 5.1))
    camera = bpy.context.object
    camera.rotation_euler = (Vector((.2, 7.8, 1.2)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 38
    scene.camera = camera
    scene.render.resolution_x, scene.render.resolution_y = 1200, 690
    scene.render.resolution_percentage = 100
    scene.render.filepath = "//habitat-blockout.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / "habitat-blockout.blend"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
