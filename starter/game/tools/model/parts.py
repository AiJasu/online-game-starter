# Models from simple shapes in Blender: a short list of parts becomes the finished model, a check and a picture in about 1 second.
# These first lines are all you need to use it. Do not read the code. A model is a file art-source/NAME.py, for example:
#
#   import sys; sys.path.insert(0, "tools/model"); from parts import *
#   color("Metal", 0x3A3D42); color("Stripe", 0xE07A10); color("Eye", 0xFF1408, glow=3)
#   part("Torso", (0, 0, 0.9))                                 # the joint: this part turns around that point
#   box((0, 0, 1.2), (0.7, 0.45, 0.45), "Metal", 0.06)         # center, size, color, bevel
#   part("ArmLeft", (0.5, 0, 1.4), parent="Torso")
#   tube((0.5, 0, 1.4), (0.5, 0, 0.9), 0.09, "Metal")          # from, to, radius
#   mirror("ArmLeft", "ArmRight")
#   finish("Assets/Models/Robot.fbx")                          # .fbx for Unity and Unreal, .glb for Godot
#
# Run from the game folder: BLENDER --background --factory-startup --python-exit-code 1 --python art-source/NAME.py
# It prints size, triangles and PASS or FAIL and writes build/NAME.png: front, side, back, slanted. Look at that picture.
#
# Everything is in meters and in the place where it belongs in the whole model. Z is up, the front looks toward -Y, his left is +X.
# Shapes go into the last part. All take turn=(x, y, z) in degrees:
#   box(center, size, color, bevel=0.02, top=1)        top=0.7 makes it narrower upward, top=(0.7, 1) only in x
#   tube(start, end, radius, color, end_radius=None, sides=16, bevel=0)      also cones, barrels, bolts (sides=6), wheels
#   ball(center, radius, color)                        radius may be (x, y, z)
#   plate(points, x, thick, color, bevel=0.01)         a side view as (y, z) points, thick in x: guns, blades, fins, wings
#   ring(center, radius, thick, color, axis="z")
#   bolts([point, ...], color, axis="y", radius=0.015) small heads, for detail
#   point("Muzzle", (x, y, z))                         an empty place for effects or for the hand
# mirror(OLD, NEW) copies a part to the other side. finish(FILE, max_triangles=5000, height=1.8) also checks the height.
# Anything else: normal Blender code (bpy, bmesh) on the object that part() returns, before finish().
import math, os, sys
import bmesh, bpy
from mathutils import Euler, Matrix, Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
_colors, _parts, _joints, _now = {}, {}, {}, None


def color(name, value, glow=0.0, metal=0.0, rough=0.55):
    """value: 0xRRGGBB, the color as it looks on screen."""
    screen = [((value >> s) & 255) / 255 for s in (16, 8, 0)]
    rgba = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in screen] + [1]
    m = bpy.data.materials.new(name)
    if not m.node_tree:
        m.use_nodes = True
    m.diffuse_color = rgba
    n = m.node_tree.nodes["Principled BSDF"].inputs
    n["Base Color"].default_value, n["Metallic"].default_value, n["Roughness"].default_value = rgba, metal, rough
    if glow:
        n["Emission Color"].default_value, n["Emission Strength"].default_value = rgba, glow
    _colors[name] = len(_colors)


def part(name, joint=(0, 0, 0), parent=None):
    global _now
    mesh = bpy.data.meshes.new(name)
    for c in _colors:
        mesh.materials.append(bpy.data.materials[c])
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    _place(o, joint, parent)
    _parts[name] = _now = o
    return o


def _place(o, joint, parent):
    _joints[o.name] = Vector(joint)
    o.parent = bpy.data.objects[parent] if parent else None
    o.location = _joints[o.name] - (_joints[parent] if parent else Vector())


def _add(bm, center, col, turn, bevel=0.0, edges=None):
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=edges or bm.edges[:], offset=bevel, segments=1, affect="EDGES", profile=0.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.material_index, f.smooth = _colors[col], True
    bm.transform(Matrix.Translation(Vector(center) - _joints[_now.name]) @ Euler([math.radians(a) for a in turn]).to_matrix().to_4x4())
    bm.from_mesh(_now.data)
    bm.to_mesh(_now.data)
    bm.free()


def box(center, size, col, bevel=0.02, top=1, turn=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    tx, ty = top if isinstance(top, (tuple, list)) else (top, top)
    for v in bm.verts:
        if v.co.z > 0:
            v.co.x, v.co.y = v.co.x * tx, v.co.y * ty
        v.co = Vector(a * b for a, b in zip(v.co, size))
    _add(bm, center, col, turn, min(bevel, min(size[0] * min(tx, 1), size[1] * min(ty, 1), size[2]) * 0.3))


def tube(start, end, radius, col, end_radius=None, sides=16, bevel=0.0, turn=(0, 0, 0)):
    a, b = Vector(start), Vector(end)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=radius, radius2=radius if end_radius is None else end_radius,
                          depth=(b - a).length)
    bm.transform((b - a).to_track_quat("Z", "Y").to_matrix().to_4x4())
    caps = {e for f in bm.faces if len(f.verts) == sides and sides != 4 for e in f.edges} if bevel else None
    _add(bm, (a + b) / 2, col, turn, bevel, list(caps) if caps else None)


def ball(center, radius, col, turn=(0, 0, 0)):
    r = radius if isinstance(radius, (tuple, list)) else (radius,) * 3
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1)
    bmesh.ops.scale(bm, vec=r, verts=bm.verts)
    _add(bm, center, col, turn)


def plate(points, x, thick, col, bevel=0.01, turn=(0, 0, 0)):
    middle = Vector((x, sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points)))
    bm = bmesh.new()
    sides = [[bm.verts.new((s * thick / 2, y - middle.y, z - middle.z)) for y, z in points] for s in (-1, 1)]
    for s in sides:
        bm.faces.new(s)
    for i in range(len(points)):
        j = (i + 1) % len(points)
        bm.faces.new((sides[0][i], sides[0][j], sides[1][j], sides[1][i]))
    _add(bm, middle, col, turn, min(bevel, thick * 0.3))


def ring(center, radius, thick, col, axis="z", turn=(0, 0, 0)):
    bm, n, m = bmesh.new(), 20, 8
    v = [[bm.verts.new(((radius + thick * math.cos(q)) * math.cos(p), (radius + thick * math.cos(q)) * math.sin(p), thick * math.sin(q)))
          for q in (2 * math.pi * k / m for k in range(m))] for p in (2 * math.pi * i / n for i in range(n))]
    for i in range(n):
        for k in range(m):
            bm.faces.new((v[i][k], v[(i + 1) % n][k], v[(i + 1) % n][(k + 1) % m], v[i][(k + 1) % m]))
    bm.transform(_axis(axis))
    _add(bm, center, col, turn)


def _axis(axis):
    return Vector({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]).to_track_quat("Z", "Y").to_matrix().to_4x4()


def bolts(points, col, axis="y", radius=0.015):
    half = _axis(axis).to_3x3() @ Vector((0, 0, radius * 0.6))
    for p in points:
        tube(Vector(p) - half, Vector(p) + half, radius, col, sides=6)


def point(name, place, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    _place(o, place, parent)
    return o


def mirror(old, new):
    a = _parts[old]
    j = _joints[old]
    o = part(new, (-j.x, j.y, j.z), a.parent.name if a.parent else None)
    bm = bmesh.new()
    bm.from_mesh(a.data)
    bm.transform(Matrix.Diagonal((-1, 1, 1, 1)))
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def finish(file, max_triangles=5000, height=None):
    scene, parts = bpy.context.scene, list(_parts.values())
    name = os.path.splitext(os.path.basename(sys.argv[sys.argv.index("--python") + 1]))[0]
    low, high, total, wrong = Vector((1e9,) * 3), Vector((-1e9,) * 3), 0, []
    for o in parts:
        o.data.set_sharp_from_angle(angle=math.radians(30))
        used = {p.material_index for p in o.data.polygons}
        for i in reversed(range(len(o.data.materials))):
            if i not in used:
                o.data.materials.pop(index=i)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        tris = sum(len(f.verts) - 2 for f in bm.faces)
        total += tris
        opened = sum(len(e.link_faces) != 2 for e in bm.edges)
        if opened or not tris:
            wrong.append(f"{o.name}: {opened} open edges" if tris else f"{o.name}: empty")
        for v in bm.verts:
            p = v.co + _joints[o.name]
            low, high = Vector(map(min, low, p)), Vector(map(max, high, p))
        bm.free()
        print(f"  {o.name}: {tris} triangles, joint {tuple(round(c, 3) for c in _joints[o.name])}")
    size = high - low
    if total > max_triangles:
        wrong.append(f"{total} triangles, more than {max_triangles}")
    if height and abs(size.z - height) > 0.02:
        wrong.append(f"{size.z:.2f} m tall instead of {height}")
    os.makedirs(os.path.dirname(os.path.abspath(file)), exist_ok=True)
    if file.endswith(".glb"):
        bpy.ops.export_scene.gltf(filepath=os.path.abspath(file), export_format="GLB", export_animations=False)
    else:
        bpy.ops.export_scene.fbx(filepath=os.path.abspath(file), object_types={"MESH", "EMPTY"}, apply_scale_options="FBX_SCALE_UNITS",
                                 mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    _picture(scene, parts, low, high, os.path.abspath(f"build/{name}.png"))
    print(f"SIZE x {size.x:.2f}, y {size.y:.2f}, z {size.z:.2f} m, lowest point {low.z:.3f}, {total} triangles")
    print("FAIL " + "; ".join(wrong) if wrong else "PASS", "-> " + file, f"-> build/{name}.png")
    if wrong:
        sys.exit(1)


def _picture(scene, parts, low, high, file):
    middle, size = (low + high) / 2, high - low
    wide = max(math.hypot(size.x, size.y), size.z * 0.5) * 1.08
    tall = (size.z * math.cos(math.radians(10)) + wide * math.sin(math.radians(10))) * 1.1
    columns = 2 if wide > size.z * 1.5 else 4
    for i, angle in enumerate((0, 90, 180, 35)):
        across, down = i % columns - (columns - 1) / 2, (i // columns - (4 // columns - 1) / 2) * tall
        turn = Matrix.Translation((across * wide, down * math.sin(math.radians(10)), -down * math.cos(math.radians(10)))) @ Matrix.Rotation(math.radians(angle), 4, "Z") @ Matrix.Translation(-middle)
        for o in parts:
            c = bpy.data.objects.new("view", o.data)
            c.matrix_world = turn @ Matrix.Translation(_joints[o.name])
            scene.collection.objects.link(c)
    for o in parts:
        o.hide_render = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type, cam.data.sensor_fit, cam.data.ortho_scale = "ORTHO", "HORIZONTAL", wide * columns
    far = wide * 6
    cam.data.clip_end = far * 3
    cam.location = (0, -far, far * math.tan(math.radians(10)))
    cam.rotation_euler = (math.radians(80), 0, 0)
    scene.render.engine = "BLENDER_WORKBENCH"
    s = scene.display.shading
    s.light, s.color_type, s.show_cavity, s.cavity_type = "STUDIO", "MATERIAL", True, "BOTH"
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("w")
    scene.world.color = (0.35, 0.35, 0.37)
    scene.render.resolution_x, scene.render.resolution_y = 1200, int(1200 * tall * (4 // columns) / (wide * columns))
    scene.render.filepath = file
    bpy.ops.render.render(write_still=True)
