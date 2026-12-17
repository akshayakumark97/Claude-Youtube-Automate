"""Headless Blender: build one shot list from a baked scene file and render it.

    Blender -b --factory-startup --python blender/build_scene.py -- SCENE.json

SCENE.json is written by studio/direct.py. Every animated value arrives baked per frame;
this script only builds puppets and keys what it is given (no creative decisions here).

Puppet = one mesh-warp plane per character (the frozen design, never cut apart), bent by
an armature whose bones rotate about the camera-facing axis. Face overlays (blink,
visemes, front layers) are small planes parented to the head bone.
"""
import json
import math
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

CELL = 10            # mesh-warp grid cell, design pixels
EPS_Y = 0.0015       # depth step between stacked layers of one puppet


def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def emission_material(name, image_path, tint=(1, 1, 1), blend="alpha", method="BLENDED"):
    """Flat emission of the image. blend="add" makes it additive light (glows, fire, rays).
    A Value node named "opacity" multiplies alpha, so fades can be keyed per frame.
    method="DITHERED" (puppet body and face layers) depth-tests instead of sorting: Eevee
    sorts BLENDED objects by their centres, which on close, low cameras put a body on top of
    its own blinks and mouths (found 2026-12-13, Ep 2). TAA samples smooth the dither."""
    mat = bpy.data.materials.new(name)
    mat.surface_render_method = method
    mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(image_path, check_existing=True)
    tex.interpolation = "Cubic"
    tex.extension = "CLIP"
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    mul.inputs[7].default_value = (*tint, 1)
    op = nt.nodes.new("ShaderNodeValue")
    op.name = "opacity"
    op.outputs[0].default_value = 1.0
    am = nt.nodes.new("ShaderNodeMath")
    am.operation = "MULTIPLY"
    em = nt.nodes.new("ShaderNodeEmission")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], mul.inputs[6])
    nt.links.new(tex.outputs["Alpha"], am.inputs[0])
    nt.links.new(op.outputs[0], am.inputs[1])
    if blend == "add":
        # emission strength = alpha*opacity, summed onto what is behind
        nt.links.new(mul.outputs[2], em.inputs["Color"])
        nt.links.new(am.outputs[0], em.inputs["Strength"])
        add = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(tr.outputs[0], add.inputs[0])
        nt.links.new(em.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs["Surface"])
    else:
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mul.outputs[2], em.inputs["Color"])
        nt.links.new(am.outputs[0], mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def key_opacity(ob, values):
    node = ob.active_material.node_tree.nodes["opacity"]
    for f, v in enumerate(values, start=1):
        node.outputs[0].default_value = v
        node.outputs[0].keyframe_insert("default_value", frame=f)


def image_plane(name, image_path, w, h, tint=(1, 1, 1), origin=(0.5, 0.5), blend="alpha",
                method="BLENDED"):
    """Plane in the XZ plane facing -Y, w x h units, origin as a fraction of the image."""
    me = bpy.data.meshes.new(name)
    ox, oz = origin
    verts = [(-ox * w, 0, -oz * h), ((1 - ox) * w, 0, -oz * h),
             ((1 - ox) * w, 0, (1 - oz) * h), (-ox * w, 0, (1 - oz) * h)]
    me.from_pydata(verts, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    me.materials.append(emission_material(name, image_path, tint, blend, method))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def key_visibility(ob, frames_visible, n_frames):
    """frames_visible: sorted list of [start, end) frame segments."""
    vis = np.zeros(n_frames + 2, bool)
    for a, b in frames_visible:
        vis[max(1, a):min(n_frames + 1, b)] = True
    prev = None
    for f in range(1, n_frames + 1):
        if vis[f] != prev:
            ob.hide_render = not vis[f]
            ob.keyframe_insert("hide_render", frame=f)
            prev = vis[f]
    if prev is None:
        ob.hide_render = True


def build_puppet(ch, tint, n_frames):
    rig_dir = ch["rig_dir"]
    rig = json.load(open(os.path.join(rig_dir, "rig.json")))
    W, H = rig["size"]
    k = rig["height"] / H                                   # world units per design pixel
    rx, ry = rig["bones"]["root"]["head"]

    def to_local(px, py):
        return ((px - rx) * k, (ry - py) * k)

    holder = bpy.data.objects.new(ch["id"], None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = (ch["x"], ch["y"], ch.get("z", 0))
    holder.scale = (-1 if ch.get("mirror") else 1, 1, 1)

    # Armature
    arm_data = bpy.data.armatures.new(ch["id"] + "_arm")
    arm = bpy.data.objects.new(ch["id"] + "_arm", arm_data)
    bpy.context.scene.collection.objects.link(arm)
    arm.parent = holder
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, b in rig["bones"].items():
        eb = arm_data.edit_bones.new(name)
        hx, hz = to_local(*b["head"])
        tx, tz = to_local(*b["tail"])
        eb.head = (hx, 0, hz)
        eb.tail = (tx, 0, tz)
        eb.roll = 0
    for name, b in rig["bones"].items():
        if b.get("parent"):
            arm_data.edit_bones[name].parent = arm_data.edit_bones[b["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")

    # Which local axis of each bone faces the camera (-Y), and its sign.
    axis_of = {}
    for name in rig["bones"]:
        m = arm_data.bones[name].matrix_local.to_3x3()
        dots = [m.col[i].dot(Vector((0, -1, 0))) for i in range(3)]
        i = int(np.argmax(np.abs(dots)))
        axis_of[name] = (i, math.copysign(1, dots[i]))
        pb = arm.pose.bones[name]
        pb.rotation_mode = "XYZ"

    # Mesh-warp plane
    nx, nz = int(math.ceil(W / CELL)), int(math.ceil(H / CELL))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    grid = {}
    pxs = np.linspace(0, W, nx + 1)
    pys = np.linspace(0, H, nz + 1)
    for j, py in enumerate(pys):
        for i, px in enumerate(pxs):
            lx, lz = to_local(px, py)
            grid[i, j] = bm.verts.new((lx, 0, lz))
    bm.verts.ensure_lookup_table()
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((grid[i, j + 1], grid[i + 1, j + 1], grid[i + 1, j], grid[i, j]))
    for f in bm.faces:
        for loop in f.loops:
            lx, lz = loop.vert.co.x, loop.vert.co.z
            loop[uvl].uv = ((lx / k + rx) / W, 1 - (ry - lz / k) / H)
    me = bpy.data.meshes.new(ch["id"] + "_mesh")
    bm.to_mesh(me)
    bm.free()
    tex = os.path.join(rig_dir, rig.get("texture", rig["image"]))
    me.materials.append(emission_material(ch["id"] + "_mat", tex, tint, method="DITHERED"))
    body = bpy.data.objects.new(ch["id"] + "_body", me)
    bpy.context.scene.collection.objects.link(body)
    body.parent = arm
    mod = body.modifiers.new("arm", "ARMATURE")
    mod.object = arm

    # Weights: deepest bones claim first, the remainder falls to their parents, root last.
    co = np.array([[(v.co.x / k + rx), (ry - v.co.z / k)] for v in me.vertices])
    depth = {}
    for name in rig["bones"]:
        d, p = 0, rig["bones"][name].get("parent")
        while p:
            d, p = d + 1, rig["bones"][p].get("parent")
        depth[name] = d
    remaining = np.ones(len(co))
    groups = {}
    for name in sorted(rig["bones"], key=lambda n: -depth[n]):
        rule = rig.get("weights", {}).get(name)
        if name == "root" or not rule:
            continue
        if rule["type"] == "above":
            w = smoothstep((rule["y"] + rule["band"] - co[:, 1]) / (2 * rule["band"]))
            if "x" in rule:
                xb = rule.get("xband", 20)
                w = w * smoothstep((co[:, 0] - rule["x"][0] + xb) / (2 * xb)) \
                      * smoothstep((rule["x"][1] + xb - co[:, 0]) / (2 * xb))
        else:                                              # capsule around the bone
            b = rig["bones"][name]
            a, t = np.array(b["head"], float), np.array(b["tail"], float)
            d = t - a
            L = np.linalg.norm(d)
            t = t + d / L * rule.get("extend", 0)
            d = t - a
            u = np.clip(((co - a) @ d) / (d @ d), 0, 1)
            dist = np.linalg.norm(co - (a + u[:, None] * d), axis=1)
            w = smoothstep((rule["r"] + rule["band"] - dist) / rule["band"])
            if "clip_y" in rule:                       # nothing below this line (cloth etc.)
                cy, cb = rule["clip_y"]
                w = w * smoothstep((cy + cb - co[:, 1]) / (2 * cb))
            if "clip_x" in rule:                       # nothing left of this line (the body)
                cx, cb = rule["clip_x"]
                w = w * smoothstep((co[:, 0] - cx + cb) / (2 * cb))
        eff = w * remaining
        remaining -= eff
        groups[name] = eff
    groups["root"] = remaining
    for name, w in groups.items():
        vg = body.vertex_groups.new(name=name)
        for idx in np.nonzero(w > 1e-4)[0]:
            vg.add([int(idx)], float(w[idx]), "REPLACE")

    # Face overlays, parented to the head bone.
    bpy.context.view_layer.update()
    overlays = {}
    for o in rig.get("overlays", []):
        x0, y0, x1, y1 = o["box"]
        w, h = (x1 - x0) * k, (y1 - y0) * k
        ob = image_plane(f"{ch['id']}_{o['name']}", os.path.join(rig_dir, o["file"]),
                         w, h, tint, method="DITHERED")
        lx, lz = to_local((x0 + x1) / 2, (y0 + y1) / 2)
        world = holder.matrix_world @ Matrix.Translation((lx, -EPS_Y * o["z"], lz))
        ob.parent = arm
        ob.parent_type = "BONE"
        ob.parent_bone = o.get("bone", "head")
        bpy.context.view_layer.update()
        ob.matrix_world = world
        overlays[o["name"]] = ob

    # Contact shadow
    shadow = ch.get("shadow")
    if shadow:
        sw = rig["height"] * shadow.get("w", 0.5)
        sh = image_plane(ch["id"] + "_shadow", shadow["image"], sw, sw * 0.18)
        sh.parent = holder
        sh.location = (0, 0.02, 0)

    # Animation tracks (per frame, baked by the director)
    for name, track in ch.get("bones", {}).items():
        pb = arm.pose.bones[name]
        i, sgn = axis_of[name]
        for f, deg in enumerate(track.get("rot", []), start=1):
            r = [0.0, 0.0, 0.0]
            r[i] = math.radians(deg) * sgn
            pb.rotation_euler = r
            pb.keyframe_insert("rotation_euler", frame=f)
        for f, s in enumerate(track.get("scale", []), start=1):
            pb.scale = (s[0], s[1], s[0]) if isinstance(s, list) else (1, s, 1)
            pb.keyframe_insert("scale", frame=f)
    for name, ob in overlays.items():
        if not next(o for o in rig["overlays"] if o["name"] == name).get("always"):
            key_visibility(ob, ch.get("overlays", {}).get(name, []), n_frames)
    key_transform(holder, ch.get("track"), base_loc=tuple(holder.location),
                  base_scale=tuple(holder.scale))
    return holder


def key_transform(ob, track, base_loc, base_scale=(1, 1, 1), base_rot=(0, 0, 0)):
    """track: per-frame lists x, y, z (location), rot (degrees, about the view axis),
    s (uniform scale multiplier). Missing keys keep the base value."""
    if not track:
        return
    n = max(len(v) for v in track.values())
    for f in range(n):
        g = lambda k, d: track[k][f] if k in track and f < len(track[k]) else d
        ob.location = (g("x", base_loc[0]), g("y", base_loc[1]), g("z", base_loc[2]))
        sc = g("s", 1.0)
        ob.scale = (base_scale[0] * sc, base_scale[1] * sc, base_scale[2] * sc)
        ob.rotation_euler = (base_rot[0], math.radians(-g("rot", 0.0)) + base_rot[1], base_rot[2])
        ob.keyframe_insert("location", frame=f + 1)
        ob.keyframe_insert("scale", frame=f + 1)
        ob.keyframe_insert("rotation_euler", frame=f + 1)


def main(scene_path):
    sc = json.load(open(scene_path))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    n = sc["frames"]
    scene.frame_start, scene.frame_end = 1, n
    scene.render.fps = sc["fps"]
    scene.render.resolution_x, scene.render.resolution_y = sc["size"]
    scene.render.resolution_percentage = sc.get("percent", 100)
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = sc.get("samples", 16)
    scene.view_settings.view_transform = "Standard"
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.filepath = sc["out"]
    world = bpy.data.worlds.new("w")
    world.color = (0, 0, 0)
    scene.world = world

    bg = sc.get("background")
    if bg:
        bgo = image_plane("background", bg["image"], bg["width"], bg["height"],
                          tuple(bg.get("tint", (1, 1, 1))))
        bgo.location = (bg["x"], bg["y"], bg["z"])
        key_transform(bgo, bg.get("track"), base_loc=tuple(bgo.location))

    # Free planes in the world (props, fire, light bursts, cracks): one image each.
    for p in sc.get("planes", []):
        ob = image_plane(p["name"], p["image"], p["w"], p["h"], tuple(p.get("tint", (1, 1, 1))),
                         tuple(p.get("origin", (0.5, 0.5))), p.get("blend", "alpha"))
        ob.location = tuple(p["pos"])
        base_rot = (math.radians(-90), 0, 0) if p.get("flat") else (0, 0, 0)   # flat: lies on the ground, top away
        ob.rotation_euler = base_rot
        key_transform(ob, p.get("track"), base_loc=tuple(p["pos"]), base_rot=base_rot)
        if "visible" in p:
            key_visibility(ob, p["visible"], n)
        if "opacity" in p:
            key_opacity(ob, p["opacity"])

    for ch in sc["characters"]:
        build_puppet(ch, tuple(ch.get("tint") or sc.get("tint", (1, 1, 1))), n)

    cam_data = bpy.data.cameras.new("cam")
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 36
    cam_data.clip_start = 0.01
    cam_data.clip_end = 200
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    for f, row in enumerate(sc["camera"], start=1):
        x, y, z, lens, tilt, roll = row[:6]
        # optional 7th value: vertical lens shift (fraction of frame height). It moves the
        # frame up or down with the camera still level, so verticals stay vertical.
        cam_data.shift_y = row[6] if len(row) > 6 else 0.0
        cam_data.keyframe_insert("shift_y", frame=f)
        cam.location = (x, y, z)
        cam.rotation_euler = (math.radians(90 + tilt), math.radians(roll), 0)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.lens = lens
        cam_data.keyframe_insert("lens", frame=f)

    # Screen-space layers (vignette, captions): planes glued in front of the camera.
    def screen_plane(name, image, frac_w, frac_h, cx=0.5, cy=0.5, depth=0.5, layer=0,
                     blend="alpha"):
        lens = sc["camera"][0][3]
        vh = 2 * depth * 18 / lens                     # visible height at that depth
        vw = vh * sc["size"][0] / sc["size"][1]
        ob = image_plane(name, image, vw * frac_w, vh * frac_h, blend=blend)
        ob.parent = cam
        ob.location = ((cx - 0.5) * vw, (0.5 - cy) * vh, -depth + layer * 1e-4)
        # camera looks down its local -Z: turn the XZ-plane image into the XY plane, top up
        ob.rotation_euler = (math.radians(-90), 0, 0)
        return ob, lens

    for i, layer in enumerate(sc.get("screen", [])):
        depth = 0.5 - 0.001 * (i + 1)
        ob, lens0 = screen_plane(layer["name"], layer["image"], layer["w"], layer["h"],
                                 layer.get("cx", 0.5), layer.get("cy", 0.5),
                                 depth=depth, blend=layer.get("blend", "alpha"))
        vh0 = 2 * depth * 18 / lens0
        vw0 = vh0 * sc["size"][0] / sc["size"][1]
        tr = layer.get("track", {})
        # keep screen layers locked to frame size while the lens animates; optional
        # per-frame cx/cy (fractions of frame), s (scale) and rot (degrees)
        for f, row in enumerate(sc["camera"], start=1):
            k = lens0 / row[3]
            g = lambda key, d: tr[key][f - 1] if key in tr and f - 1 < len(tr[key]) else d
            m = g("s", 1.0)
            ob.scale = (k * m, k * m, k * m)
            sh = row[6] if len(row) > 6 else 0.0       # follow the lens shift
            ob.location = ((g("cx", layer.get("cx", 0.5)) - 0.5) * vw0 * k,
                           (0.5 - g("cy", layer.get("cy", 0.5)) + sh) * vh0 * k, -depth)
            ob.rotation_euler = (math.radians(-90), 0, math.radians(g("rot", 0.0)))
            ob.keyframe_insert("scale", frame=f)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
        if "visible" in layer:
            key_visibility(ob, layer["visible"], n)
        if "opacity" in layer:
            key_opacity(ob, layer["opacity"])

    for ob in bpy.data.objects:
        if ob.animation_data and ob.animation_data.action:
            for fc in _fcurves(ob.animation_data.action):
                for kp in fc.keyframe_points:
                    if fc.data_path != "hide_render":
                        kp.interpolation = "LINEAR"
    if cam_data.animation_data:
        for fc in _fcurves(cam_data.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

    if sc.get("save_blend"):
        bpy.ops.wm.save_as_mainfile(filepath=sc["save_blend"])
    frames = sc.get("only_frames")
    if frames:
        for f in frames:
            scene.frame_set(f)
            scene.render.filepath = sc["out"] + f"{f:04d}.png"
            bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)


def _fcurves(action):
    """Blender 4.4+ layered actions keep fcurves in channelbags."""
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out.extend(bag.fcurves)
    return out


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
