"""Render a silent vertical 3D short: What If Gravity Vanished?"""
import bpy
import math
import random
from pathlib import Path
from mathutils import Vector

ROOT = str(Path(__file__).resolve().parent.parent)
MODEL = str(Path(ROOT) / "assets/polyhaven/pocket_watch_gltf/pocket_watch_1k.gltf")
OUT = str(Path(ROOT) / "render/frames/frame_")
Path(OUT).parent.mkdir(parents=True, exist_ok=True)

random.seed(12)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    pass

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples = 2
scene.render.resolution_x = 216
scene.render.resolution_y = 384
scene.render.resolution_percentage = 100
scene.render.fps = 12
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = False
scene.render.filepath = OUT
scene.render.use_file_extension = True
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.8
scene.camera = None

def principled(name, color, metallic=0.0, roughness=0.4, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return m

floor_mat = principled("Midnight slate", (0.014, 0.025, 0.043), 0.32, 0.27)
gold_mat = principled("Warm brass accents", (0.58, 0.27, 0.075), 0.78, 0.24)
drop_mat = principled("Suspended rain glass", (0.34, 0.63, 0.78), 0.24, 0.12)
glow_mat = principled("Time fracture glow", (0.8, 0.45, 0.12), 0.1, 0.18, (1.0, 0.36, 0.07), 3.0)

# A dark stage gives the CC0 watch high contrast and a cinematic pool of light.
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.12))
floor = bpy.context.object
floor.name = "Endless midnight stage"
floor.data.materials.append(floor_mat)

# Subtle circular platform and machined brass rim.
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=1.38, depth=0.12, location=(0, 0, -0.03))
plinth = bpy.context.object
plinth.name = "Floating clockwork plinth"
plinth.data.materials.append(principled("Blackened steel", (0.025, 0.041, 0.057), 0.72, 0.22))
bev = plinth.modifiers.new("Soft machined edges", "BEVEL")
bev.width, bev.segments = 0.055, 4
plinth.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
bpy.ops.mesh.primitive_torus_add(major_radius=1.32, minor_radius=0.012, major_segments=128, minor_segments=12, location=(0, 0, 0.035))
bpy.context.object.name = "Fine brass inlay"
bpy.context.object.data.materials.append(gold_mat)

# Import the original Poly Haven model, including the linked texture set.
bpy.ops.import_scene.gltf(filepath=MODEL)
watch_parts = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith("pocket_watch_")]
if not watch_parts:
    raise RuntimeError("Poly Haven pocket watch model did not import")
watch_root = bpy.data.objects.new("WATCH | Poly Haven CC0", None)
scene.collection.objects.link(watch_root)
for obj in watch_parts:
    obj.parent = watch_root
    obj.scale = (13.8, 13.8, 13.8)
    # Keep the model front facing the camera, with its dial upright.
    obj.location.z += 1.35 / 13.8
watch_root.location = (0, 0.08, 1.35)
watch_root.rotation_euler = (0, 0, 0)

# Rain rises when gravity disappears, then falls when it returns.
drops = []
for i in range(22):
    x = random.uniform(-2.0, 2.0)
    y = random.uniform(-0.35, 0.3)
    z = random.uniform(0.35, 3.65)
    radius = random.uniform(0.018, 0.055)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=radius, location=(x, y, z))
    d = bpy.context.object
    d.name = f"Frozen raindrop {i+1:02d}"
    d.scale = (0.68, 0.68, random.uniform(1.1, 1.8))
    d.data.materials.append(drop_mat)
    for p in d.data.polygons:
        p.use_smooth = True
    drops.append((d, z))

def animate_zero_g(obj, base_z, lift=2.0, phase=0.0):
    """Rise for ten seconds, drift, then return when gravity comes back."""
    base_x = obj.location.x
    for frame, offset in ((1, 0), (54, 0), (90, lift * 0.6),
                          (120, lift), (180, lift * 1.12),
                          (192, lift * 0.98), (204, lift * 0.68),
                          (216, lift * 0.22), (228, 0), (360, 0)):
        obj.location.z = base_z + offset
        obj.location.x = base_x + math.sin(frame / 47 + phase) * 0.06
        obj.keyframe_insert(data_path="location", frame=frame)
    if obj.animation_data and obj.animation_data.action:
        for curve in obj.animation_data.action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = "BEZIER"

for i, (drop, base_z) in enumerate(drops):
    animate_zero_g(drop, base_z, lift=random.uniform(1.2, 2.8), phase=i)

# Floating brass dust catches the light as the city loses its anchor.
for i in range(54):
    x = random.uniform(-4.2, 4.2)
    y = random.uniform(-1.0, 1.3)
    z = random.uniform(0.15, 5.2)
    r = random.uniform(0.004, 0.013)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(x, y, z))
    p = bpy.context.object
    p.name = f"Gilded dust {i+1:03d}"
    p.data.materials.append(glow_mat if i % 7 == 0 else gold_mat)
    animate_zero_g(p, z, lift=random.uniform(0.6, 2.3), phase=i * 0.4)

# A compact frozen city street carries the pilot's original robot-through-the-rain premise.
road_mat = principled("Wet asphalt", (0.022, 0.038, 0.056), 0.18, 0.23)
concrete = principled("Blue stone buildings", (0.035, 0.073, 0.115), 0.28, 0.31,
                      (0.035, 0.075, 0.14), 0.7)
window_mat = principled("Lit windows", (0.38, 0.19, 0.065), 0.05, 0.32, (1.0, 0.29, 0.065), 1.7)
cyan_mat = principled("Portal cyan", (0.025, 0.36, 0.62), 0.2, 0.18, (0.02, 0.48, 1.0), 5.0)
road = bpy.data.objects.new("Long rain-slick avenue", bpy.data.meshes.new("Avenue mesh"))
scene.collection.objects.link(road)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -13, -0.07))
road = bpy.context.object
road.name = "Long rain-slick avenue"
road.location.y = 13
road.dimensions = (12, 42, 0.16)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
road.data.materials.append(road_mat)

def cube(name, location, dimensions, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel:
        mod = obj.modifiers.new("Soft edges", "BEVEL")
        mod.width, mod.segments = bevel, 2
    return obj

for side in (-1, 1):
    for j, y in enumerate((7, 14, 22, 30)):
        h = (8, 12, 9, 15)[j]
        x = side * (7.2 + (j % 2) * 1.2)
        cube(f"Tower {side} {j}", (x, y, h / 2 - 0.02), (4.6, 5.5, h), concrete, 0.08)
        # Sparse amber window grids add scale without becoming a wall of detail.
        for row in range(1, int(h / 2.3)):
            for col in (-1, 0, 1):
                wx = x + col * 1.05
                wy = y - 2.78 if side < 0 else y + 2.78
                cube(f"Window {side}-{j}-{row}-{col}", (wx, wy, row * 2.05), (0.48, 0.035, 0.88), window_mat)

# Broken center-line dashes reflect the amber clockwork palette.
for y in range(4, 32, 4):
    cube(f"Center line {y}", (0, y, 0.025), (0.075, 1.25, 0.025), gold_mat)

# Imported CC0 RobotExpressive model, pulled gently upward during zero gravity.
bpy.ops.import_scene.gltf(filepath=str(Path(ROOT) / "whatif/robot.glb"))
robot = bpy.data.objects.get("RobotArmature")
if robot:
    robot.name = "Robot | CC0 RobotExpressive"
    robot.location = (-0.8, 3.5, 0.02)
    animate_zero_g(robot, 0.02, lift=0.9, phase=1.7)
    # The GLB walking action contains a 0.01 root scale; compensate so the
    # posed character remains human-sized in Blender's metre-based scene.
    robot.scale = (20.0, 20.0, 20.0)
    robot.rotation_euler[2] = math.radians(165)
    robot_meshes = [o for o in scene.objects if o.type == "MESH" and o.parent == robot]
    for mesh in robot_meshes:
        for mat in mesh.data.materials:
            if mat and mat.use_nodes:
                shader = mat.node_tree.nodes.get("Principled BSDF")
                if shader and "Emission Strength" in shader.inputs:
                    shader.inputs["Emission Strength"].default_value = 0.12
    action = bpy.data.actions.get("Walking_RobotArmature")
    if action:
        robot.animation_data_create()
        track = robot.animation_data.nla_tracks.new()
        strip = track.strips.new("Approach the stopped second", 1, action)
        strip.repeat = 8
        strip.blend_type = "REPLACE"
    head = bpy.data.objects.get("Head")
    head_action = bpy.data.actions.get("Walking_Head")
    if head and head_action:
        head.animation_data_create()
        track = head.animation_data.nla_tracks.new()
        strip = track.strips.new("Head follows the avenue", 1, head_action)
        strip.repeat = 8
        strip.blend_type = "REPLACE"

# A luminous oval at the end of the avenue becomes the final visual question.
bpy.ops.mesh.primitive_torus_add(major_radius=1.38, minor_radius=0.085, major_segments=96, minor_segments=16,
                                location=(0, 30.7, 2.25), rotation=(math.radians(90), 0, 0))
portal = bpy.context.object
portal.name = "Open time fracture"
portal.scale = (1, 1.55, 1)
portal.data.materials.append(cyan_mat)
for i in range(11):
    z = 0.65 + i * 0.33
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.055,
                                         location=(random.uniform(-0.9, 0.9), 29.8, z))
    d = bpy.context.object
    d.name = f"City rain {i+1:02d}"
    d.data.materials.append(drop_mat)
    animate_zero_g(d, z, lift=1.4 + i * 0.08, phase=i * 0.7)

def area(name, loc, energy, color, size, target=(0, 0, 1.3)):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj

area("Amber key | upper left", (-3.8, -4.5, 5.3), 260, (1.0, 0.59, 0.31), 4.5)
area("Cold rim | right", (3.4, 1.0, 3.7), 300, (0.18, 0.53, 1.0), 3.2)
area("Soft face fill", (0.0, -5.2, 1.25), 80, (0.76, 0.84, 1.0), 3.4)
area("Top glint", (0.0, 0.0, 6.3), 130, (1.0, 0.75, 0.39), 2.5)
area("Portal spill", (0.0, 28.5, 3.0), 600, (0.08, 0.48, 1.0), 4.0, target=(0, 34, 1.5))
area("Robot face light", (0.0, 1.2, 4.6), 500, (0.35, 0.68, 1.0), 3.0, target=(-0.8, 3.5, 1.1))
area("Avenue soft fill", (-5.0, 13.0, 7.5), 700, (0.25, 0.42, 0.72), 9.0, target=(0, 18, 0.6))

cam_data = bpy.data.cameras.new("Slow orbit camera")
cam = bpy.data.objects.new("Slow orbit camera", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.lens = 58
cam_data.sensor_fit = "VERTICAL"
cam_data.dof.use_dof = False
cam_data.dof.focus_object = watch_root
cam_data.dof.aperture_fstop = 4.0

def aim_camera(frame, loc, target=(0, 0, 1.38), lens=None):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    if lens is not None:
        cam_data.lens = lens
    cam.keyframe_insert(data_path="location", frame=frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=frame)
    cam_data.keyframe_insert(data_path="lens", frame=frame)

FPS = 12
DURATION = 30
END = FPS * DURATION
scene.frame_start = 1
scene.frame_end = END

# Begin at the pocket watch, then stay close enough to read the robot's lift and fall.
aim_camera(1, (0.18, -5.7, 1.65), target=(0, -0.1, 1.35), lens=88)
aim_camera(42, (-6.0, -2.0, 3.1), target=(-0.8, 3.5, 0.8), lens=48)
aim_camera(54, (-4.6, -1.0, 2.5), target=(-0.8, 3.5, 0.35), lens=48)
aim_camera(176, (-4.4, -0.8, 3.0), target=(-0.8, 3.5, 1.25), lens=48)
aim_camera(228, (-4.6, -1.0, 2.5), target=(-0.8, 3.5, 0.35), lens=48)
aim_camera(270, (0.2, -4.0, 3.2), target=(0, 14.0, 2.5), lens=37)
aim_camera(300, (-0.5, 4.0, 4.0), target=(0, 30.4, 2.25), lens=34)
aim_camera(END, (0.3, 4.0, 4.0), target=(0, 30.4, 2.25), lens=34)
for obj in (cam,):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for key in fc.keyframe_points:
                key.interpolation = "BEZIER"

# The second hand sweeps briefly, then locks at the decisive frame.
seconds = next((o for o in watch_parts if "hand_secondes" in o.name), None)
minutes = next((o for o in watch_parts if "hand_minutes" in o.name), None)
hours = next((o for o in watch_parts if "hand_hours" in o.name), None)
if seconds:
    seconds.rotation_mode = "XYZ"
    for f, angle in [(1, 0.0), (26, -math.radians(288)), (27, -math.radians(288)), (END, -math.radians(288))]:
        seconds.rotation_euler[1] = angle
        seconds.keyframe_insert(data_path="rotation_euler", frame=f)
if minutes:
    minutes.rotation_mode = "XYZ"
    for f, angle in [(1, 0), (END, -math.radians(7))]:
        minutes.rotation_euler[1] = angle
        minutes.keyframe_insert(data_path="rotation_euler", frame=f)
if hours:
    hours.rotation_mode = "XYZ"
    for f, angle in [(1, 0), (END, -math.radians(2))]:
        hours.rotation_euler[1] = angle
        hours.keyframe_insert(data_path="rotation_euler", frame=f)

# The raindrops move until the central second hand freezes at frame 55.
for i, (drop, z) in enumerate(drops):
    start_z = z + random.uniform(0.25, 0.75)
    end_z = z
    drop.location.z = start_z
    drop.keyframe_insert(data_path="location", frame=1)
    drop.location.z = end_z
    drop.keyframe_insert(data_path="location", frame=26)
    drop.keyframe_insert(data_path="location", frame=27)
    drop.keyframe_insert(data_path="location", frame=END)
    if drop.animation_data and drop.animation_data.action:
        for fc in drop.animation_data.action.fcurves:
            for key in fc.keyframe_points:
                key.interpolation = "LINEAR"

# Tiny breathing flare before time stops, then a steady ember.
scene.world.color = (0.006, 0.009, 0.016)
world = bpy.data.worlds.new("Blue-black studio") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.003, 0.007, 0.016, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.32

scene.use_nodes = True
nodes = scene.node_tree.nodes
nodes.clear()
rl = nodes.new("CompositorNodeRLayers")
glare = nodes.new("CompositorNodeGlare")
glare.glare_type = "FOG_GLOW"
glare.quality = "LOW"
glare.threshold = 2.4
glare.size = 7
comp = nodes.new("CompositorNodeComposite")
scene.node_tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
scene.node_tree.links.new(glare.outputs["Image"], comp.inputs["Image"])

# Keep preview render tractable while preserving polished antialiasing.
scene.render.resolution_percentage = 100
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = OUT
scene.render.use_overwrite = True
scene.render.image_settings.color_depth = "8"
scene.render.dither_intensity = 1.0
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_set(1)

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(Path(ROOT) / "whatif_gravity_vanished.blend"))
bpy.ops.render.render(animation=True)
