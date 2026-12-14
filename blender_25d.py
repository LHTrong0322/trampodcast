"""Trọng 14/12: bản thử 2 "Blender 2.5D" cho 60 giây đầu NVDA (chỉ công cụ miễn phí).
Giữ nguyên ảnh Pudgy 2D, đặt từng lớp lên mặt phẳng trong không gian 3D (phông xa, nhân vật giữa, đồ vật gần),
rồi dùng máy quay thật: đẩy sâu, lệch ngang, xoá phông (DOF), ánh sáng đèn vùng, bóng đổ mềm.
Nhân vật là con rối: lưới mịn + khung xương 1 xương đầu, trọng số mềm quanh đầu (cùng công thức rig_detect.warp_map),
nên đầu nghiêng quanh cổ mà thân đứng yên; mí mắt gắn theo xương đầu, chớp theo nhịp riêng; linh vật mở mỏ theo giọng.
Chữ và số liệu KHÔNG vẽ ở đây: Manim vẽ lớp trong suốt (manim_mg.py), ffmpeg ghép (style2_combine.py).

Chạy (bpy 5.x qua pip): python blender_25d.py --spec hybrid-test/rig-nvda60.json --shots A,C --out out/frames [--amp amp.json]
Ghi ảnh từng khung vào out/frames/<ID>/0001.png ...
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import rig_detect  # noqa: E402

CAM_DIST = 10.0          # máy quay cách lớp nhân vật
LENS = 50.0
SENSOR = 36.0
FRAME_W = CAM_DIST * SENSOR / LENS            # 7.2 đơn vị ngang ở lớp nhân vật
FRAME_H = FRAME_W * 9 / 16
BG_DEPTH = 9.0           # phông sau lớp nhân vật
PROP_DEPTH = -0.6        # đồ vật gần máy hơn
import os
DEBUG_TILT = float(os.environ.get('B25D_DEBUG_TILT', '0'))  # chỉ để kiểm tay
HEAD_SIGN = -1.0         # chiều xoay mí mắt cho khớp chiều xoay xương đầu (kiểm bằng ảnh thử)
TMP = Path("/tmp/b25d")


def blink_k(t: float, seed: float) -> float:
    """Giống blinkK trong RigTest.tsx: nhịp chớp 2,6 đến 4,8 giây, thỉnh thoảng chớp đôi."""
    acc = 0.6 + (seed % 1.3)
    i = 0
    while acc < t + 1:
        d = t - acc
        if 0 <= d < 0.2:
            return d / 0.07 if d < 0.07 else (1.0 if d < 0.1 else 1 - (d - 0.1) / 0.1)
        r = abs(math.sin(seed * 12.9898 + i * 78.233) * 43758.5453) % 1
        acc += 0.32 if r < 0.18 else 2.6 + r * 2.2
        i += 1
    return 0.0


def ease(p: float) -> float:
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


def spring(t: float, k: float = 7.0) -> float:
    """Lò xo tắt dần đơn giản: 0 lên 1, vượt nhẹ rồi về."""
    if t <= 0:
        return 0.0
    return 1 - math.exp(-k * t) * math.cos(1.6 * k * t * 0.9)


# ---------- dựng cảnh ----------
def reset(fps: int, w: int, h: int, samples: int):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 2
    sc.cycles.transparent_max_bounces = 16
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.fps = fps
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"     # giữ đúng màu phẳng của ảnh vẽ
    sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.96, 0.95, 0.92, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    sc.world = world
    return sc


def img(path: Path):
    return bpy.data.images.load(str(path), check_existing=True)


def image_material(name: str, image, emit: float = 0.78, alt=None, lit: float = 1.0):
    """Ảnh phẳng: phần lớn tự phát sáng (giữ màu vẽ), phần còn lại ăn đèn để có vùng sáng tối thật.
    alt: ảnh thứ 2 (mỏ mở), chọn bằng giá trị 'swap' (khoá từng khung)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Cubic"
    col, alpha = tex.outputs["Color"], tex.outputs["Alpha"]
    swap = None
    if alt is not None:
        tex2 = nt.nodes.new("ShaderNodeTexImage")
        tex2.image = alt
        swap = nt.nodes.new("ShaderNodeValue")
        swap.name = "swap"
        mixc = nt.nodes.new("ShaderNodeMix")
        mixc.data_type = "RGBA"
        nt.links.new(swap.outputs[0], mixc.inputs["Factor"])
        nt.links.new(col, mixc.inputs[6])
        nt.links.new(tex2.outputs["Color"], mixc.inputs[7])
        mixa = nt.nodes.new("ShaderNodeMix")
        nt.links.new(swap.outputs[0], mixa.inputs["Factor"])
        nt.links.new(alpha, mixa.inputs[2])
        nt.links.new(tex2.outputs["Alpha"], mixa.inputs[3])
        col, alpha = mixc.outputs[2], mixa.outputs[0]
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(col, em.inputs["Color"])
    em.inputs["Strength"].default_value = emit
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    if lit < 1.0:   # bớt phần ăn đèn (giấy trắng dễ cháy sáng)
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        nt.links.new(col, mul.inputs[6])
        mul.inputs[7].default_value = (lit, lit, lit, 1)
        nt.links.new(mul.outputs[2], df.inputs["Color"])
    else:
        nt.links.new(col, df.inputs["Color"])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(em.outputs[0], add.inputs[0])
    nt.links.new(df.outputs[0], add.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(alpha, mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.blend_method = "HASHED" if hasattr(m, "blend_method") else None
    return m, swap


def plane(name: str, w: float, h: float, cuts: int = 0):
    """Mặt phẳng đứng (pháp tuyến nhìn về máy quay ở -Y), gốc ở giữa đáy, uv phủ cả ảnh."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=max(1, cuts) + 1, y_subdivisions=max(1, cuts) + 1, size=1)
    ob = bpy.context.active_object
    ob.name = name
    me = ob.data
    for v in me.vertices:
        x, y = v.co.x + 0.5, v.co.y + 0.5            # 0..1
        v.co = Vector(((x - 0.5) * w, 0.0, y * h))
    ob.data.update()
    return ob


def frame_to_world(x: float, y: float, depth: float, cam_y: float = -CAM_DIST):
    """Toạ độ khung (0..1, gốc trên trái) ở lớp nhân vật, chiếu sang lớp có độ sâu depth để nhìn đúng chỗ từ máy quay."""
    s = (depth - cam_y) / (0 - cam_y)
    return (x - 0.5) * FRAME_W * s, depth, (0.5 - y) * FRAME_H * s, s


def shadow_png(src: Path, key: str) -> Path:
    """Bóng mềm: lấy kênh alpha của ảnh, làm mờ, tô đen."""
    out = TMP / "shadow" / f"{key}.png"
    if out.exists():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGBA")
    a = im.split()[3].filter(ImageFilter.GaussianBlur(max(6, im.width // 60)))
    sh = Image.new("RGBA", im.size, (12, 16, 40, 0))
    sh.putalpha(a.point(lambda v: int(v * 0.42)))
    sh.save(out)
    return out


def paper_png() -> Path:
    out = TMP / "paper.png"
    if out.exists():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    W, H = 2400, 1350
    im = Image.new("RGB", (W, H), (251, 248, 241))
    px = np.array(im).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    dots = (((xx % 46) - 23) ** 2 + ((yy % 46) - 23) ** 2) < 7
    px[dots] = (225, 217, 196)
    rng = np.random.default_rng(3)
    px += rng.normal(0, 2.2, px.shape)
    Image.fromarray(np.clip(px, 0, 255).astype(np.uint8)).save(out)
    return out


def head_weights(ob, rig: dict, W: float, H: float):
    """Nhóm đỉnh 'head': trọng số mềm như rig_detect.warp_map (1 trong đầu, 0 ở thân, chuyển mềm ở cổ)."""
    head = rig["head"]
    vg = ob.vertex_groups.new(name="head")
    cx, cy = head["cx"], head["cy"]
    rx, up, down = head["rx"], head["up"], head["down"]
    f = head["feather"] / max(rx, down)
    for v in ob.data.vertices:
        u = v.co.x / W + 0.5                 # 0..1 ngang ảnh
        t = 1 - v.co.z / H                   # 0..1 từ trên xuống
        ry = up if t < cy else down
        r = math.sqrt(((u - cx) / rx) ** 2 * (rig["w"] / rig["w"]) + ((t - cy) / ry) ** 2)
        w = min(1.0, max(0.0, (1 + f - r) / (2 * f)))
        w = w * w * (3 - 2 * w)
        if w > 0:
            vg.add([v.index], w, "REPLACE")


def lid_material(name: str, color: str):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    uv = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs[0])
    k = nt.nodes.new("ShaderNodeValue")
    k.name = "blink"
    # che từ trên xuống: (1 - v) < k
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(sep.outputs["Y"], inv.inputs[1])
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    nt.links.new(inv.outputs[0], lt.inputs[0])
    nt.links.new(k.outputs[0], lt.inputs[1])
    # trong hình elip: (2u-1)^2 + (2v-1)^2 < 1
    vec = nt.nodes.new("ShaderNodeVectorMath")
    vec.operation = "SUBTRACT"
    nt.links.new(uv.outputs["UV"], vec.inputs[0])
    vec.inputs[1].default_value = (0.5, 0.5, 0)
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(vec.outputs[0], ln.inputs[0])
    lt2 = nt.nodes.new("ShaderNodeMath")
    lt2.operation = "LESS_THAN"
    nt.links.new(ln.outputs["Value"], lt2.inputs[0])
    lt2.inputs[1].default_value = 0.5
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(lt.outputs[0], mul.inputs[0])
    nt.links.new(lt2.outputs[0], mul.inputs[1])
    c = color.lstrip("#")
    rgb = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x ** 2.2 for x in rgb]
    # đường mi khép (xanh đậm) ở mép dưới mí khi mắt nhắm quá nửa
    lo = nt.nodes.new("ShaderNodeMath")
    lo.operation = "SUBTRACT"
    nt.links.new(k.outputs[0], lo.inputs[0])
    lo.inputs[1].default_value = 0.13
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    nt.links.new(inv.outputs[0], gt.inputs[0])
    nt.links.new(lo.outputs[0], gt.inputs[1])
    half = nt.nodes.new("ShaderNodeMath")
    half.operation = "GREATER_THAN"
    nt.links.new(k.outputs[0], half.inputs[0])
    half.inputs[1].default_value = 0.45
    band = nt.nodes.new("ShaderNodeMath")
    band.operation = "MULTIPLY"
    nt.links.new(gt.outputs[0], band.inputs[0])
    nt.links.new(half.outputs[0], band.inputs[1])
    colm = nt.nodes.new("ShaderNodeMix")
    colm.data_type = "RGBA"
    nt.links.new(band.outputs[0], colm.inputs["Factor"])
    colm.inputs[6].default_value = (*lin, 1)
    colm.inputs[7].default_value = (0.012, 0.012, 0.03, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(colm.outputs[2], em.inputs["Color"])
    em.inputs["Strength"].default_value = 0.78
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    nt.links.new(colm.outputs[2], df.inputs["Color"])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(em.outputs[0], add.inputs[0])
    nt.links.new(df.outputs[0], add.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m, k


def key_value(node, frame: int, value: float, constant: bool = False):
    node.outputs[0].default_value = value
    node.outputs[0].keyframe_insert("default_value", frame=frame)
    if constant:
        fc = node.id_data.animation_data.action
        _ = fc


def set_constant(idblock):
    ad = getattr(idblock, "animation_data", None)
    if not ad or not ad.action:
        return
    for fc in _fcurves(ad.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"


def _fcurves(action):
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return action.fcurves
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out.extend(bag.fcurves)
    return out


def add_char(c: dict, shot: dict, fps: int, n: int, amp: list[float], idx: str):
    src = ROOT / c["src"]
    im = Image.open(src)
    iw, ih = im.size
    x, y, z, s = frame_to_world(c["x"], c["y"], 0.0)
    H = c["h"] * FRAME_H
    W = H * iw / ih
    rig = rig_detect.rig(src) if c.get("rig") else None
    has_head = bool(rig and rig["head"])
    ob = plane(f"char{idx}", W, H, cuts=90 if has_head else 0)
    alt = img(ROOT / c["talk"]) if c.get("talk") else None
    mat, swap = image_material(f"m{idx}", img(src), alt=alt)
    ob.data.materials.append(mat)
    ob.location = (x, 0.0, z)
    if c.get("flip"):
        ob.scale.x = -1
    # bóng mềm phía sau, lệch xuống phải
    sh = plane(f"sh{idx}", W, H)
    smat, _ = image_material(f"sm{idx}", img(shadow_png(src, f"{Path(c['src']).stem}")), emit=1.0)
    sh.data.materials.append(smat)
    sh.location = (x + 0.12, 0.35, z - 0.06)
    sh.parent = None
    seed = c.get("seed", c["x"] * 7.3 + c["y"] * 3.1)
    t_in = (c.get("t", shot["start"]) - shot["start"])
    an = c.get("anim", "up")
    talking = bool(c.get("talk"))
    tilt = c.get("tilt", 1.6)
    arm_ob = None
    lids = []
    px = pz = 0.0
    if has_head:
        hd = rig["head"]
        arm = bpy.data.armatures.new(f"arm{idx}")
        arm_ob = bpy.data.objects.new(f"arm{idx}", arm)
        bpy.context.scene.collection.objects.link(arm_ob)
        bpy.context.view_layer.objects.active = arm_ob
        bpy.ops.object.mode_set(mode="EDIT")
        b = arm.edit_bones.new("head")
        px, pz = (hd["px"] - 0.5) * W, (1 - hd["py"]) * H
        b.head = Vector((px, 0, pz))
        b.tail = Vector((px, 0, pz + 0.4))
        bpy.ops.object.mode_set(mode="OBJECT")
        arm_ob.location = ob.location
        head_weights(ob, {**rig, "w": iw}, W, H)
        mod = ob.modifiers.new("arm", "ARMATURE")
        mod.object = arm_ob
        ob.parent = None
        # mí mắt: tự tính vị trí theo góc nghiêng đầu từng khung (xoay quanh cổ), nên luôn khớp mắt
        lids = []
        for k, e in enumerate(rig["faces"][0]["eyes"]):
            ew, eh = e["w"] * W * 1.36, e["h"] * H * 1.32
            lid = plane(f"lid{idx}_{k}", ew, eh)
            lmat, blink = lid_material(f"lm{idx}_{k}", e["lid"])
            lid.data.materials.append(lmat)
            rel = Vector(((e["x"] - 0.5) * W - px, -0.004, (1 - e["y"]) * H - eh / 2 - pz))
            lids.append((lid, blink, rel))
            for fr in range(0, n + 1):
                g = fr / fps - t_in
                key_value(blink, fr + 1, (float(os.environ.get('B25D_DEBUG_BLINK', '0.6')) if DEBUG_TILT else blink_k(g, seed)) if g >= 0 else 0.0)
    elif rig:
        # ảnh nhiều mặt: chỉ chớp mắt, mí gắn thẳng vào mặt phẳng
        for k, e in enumerate([e for f in rig["faces"] for e in f["eyes"]]):
            ew, eh = e["w"] * W * 1.36, e["h"] * H * 1.32
            lid = plane(f"lid{idx}_{k}", ew, eh)
            lmat, blink = lid_material(f"lm{idx}_{k}", e["lid"])
            lid.data.materials.append(lmat)
            lid.location = ((e["x"] - 0.5) * W, -0.004, (1 - e["y"]) * H - eh / 2)
            lid.parent = ob
            for fr in range(0, n + 1):
                g = fr / fps - t_in
                key_value(blink, fr + 1, blink_k(g, seed + k * 0.37 * (k // 2)) if g >= 0 else 0.0)
    # chuyển động: vào cảnh, nhích nhẹ, nghiêng đầu, mỏ
    base = Vector(ob.location)
    for fr in range(0, n + 1):
        g = fr / fps - t_in
        k = spring(g, 6.0) if g >= 0 else 0.0
        a = amp[min(len(amp) - 1, int(shot["start"] * fps) + fr)] if amp else 0.0
        off = Vector((0, 0, 0))
        if an == "up":
            off.z = -(1 - min(1.2, k)) * FRAME_H * 0.4
        elif an == "left":
            off.x = -(1 - min(1.2, k)) * FRAME_W * 0.6
        elif an == "right":
            off.x = (1 - min(1.2, k)) * FRAME_W * 0.6
        off.z += math.sin(g * 2.1 + seed) * 0.012 - (a * 0.02 if talking else 0)
        loc = base + off
        for o in (ob, arm_ob):
            if o is not None:
                o.location = loc
                o.keyframe_insert("location", frame=fr + 1)
        sh.location = loc + Vector((0.12, 0.35, -0.06))
        sh.keyframe_insert("location", frame=fr + 1)
        if arm_ob is not None:
            deg = tilt * math.sin(g * 1.35 + seed) + 0.7 * math.sin(g * 0.57 + seed * 2.1)
            if talking:
                deg += 2.2 * a * math.sin(g * 6.2 + seed)
            if DEBUG_TILT:
                deg = DEBUG_TILT
            pb = arm_ob.pose.bones["head"]
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = (0, 0, math.radians(deg))
            pb.keyframe_insert("rotation_euler", frame=fr + 1)
            th = math.radians(deg) * HEAD_SIGN
            for lid, _b, rel in lids:
                rx_ = rel.x * math.cos(th) + rel.z * math.sin(th)
                rz_ = -rel.x * math.sin(th) + rel.z * math.cos(th)
                lid.location = loc + Vector((px + rx_, rel.y, pz + rz_))
                lid.rotation_euler = (0, th, 0)
                lid.keyframe_insert("location", frame=fr + 1)
                lid.keyframe_insert("rotation_euler", frame=fr + 1)
        if swap is not None:
            nxt = max(a, amp[min(len(amp) - 1, int(shot["start"] * fps) + fr + 1)] if amp else 0)
            open_ = talking and nxt > 0.3 and (((fr >> 1) % 3) != 2 or a > 0.6)
            key_value(swap, fr + 1, 1.0 if open_ else 0.0)
    if swap is not None:
        set_constant(mat.node_tree)
    return ob


def add_prop(p: dict, shot: dict, fps: int, n: int, idx: str):
    src = ROOT / p["src"]
    iw, ih = Image.open(src).size
    x, y, z, s = frame_to_world(p["x"], p["y"], PROP_DEPTH)
    H = p["h"] * FRAME_H * s
    W = H * iw / ih
    ob = plane(f"prop{idx}", W, H)
    mat, _ = image_material(f"pm{idx}", img(src), emit=0.85)
    ob.data.materials.append(mat)
    zc = z - H / 2
    sh = plane(f"psh{idx}", W, H)
    smat, _ = image_material(f"psm{idx}", img(shadow_png(src, Path(p["src"]).stem)), emit=1.0)
    sh.data.materials.append(smat)
    t_in = p.get("t", shot["start"]) - shot["start"]
    t_out = (p["out"] - shot["start"]) if p.get("out") is not None else None
    for fr in range(0, n + 1):
        g = fr / fps - t_in
        k = spring(g, 8.0) if g >= 0 else 0.0
        sc = max(0.001, 0.55 + 0.45 * min(1.15, k)) if g >= 0 else 0.001
        if t_out is not None and fr / fps > t_out - 0.2:
            sc *= max(0.001, (t_out - fr / fps) / 0.2)
        fl = math.sin(g * 1.8 + p["x"] * 9) * 0.03
        ob.location = (x, PROP_DEPTH, zc + fl)
        ob.scale = (sc, sc, sc)
        sh.location = (x + 0.1, PROP_DEPTH + 0.3, zc + fl - 0.08)
        sh.scale = (sc, sc, sc)
        for o in (ob, sh):
            o.keyframe_insert("location", frame=fr + 1)
            o.keyframe_insert("scale", frame=fr + 1)


def add_background(shot: dict, cam_travel: float):
    if shot["kind"] == "scene" and shot.get("set"):
        src = ROOT / shot["set"]
        emit = 0.7
    else:
        src = paper_png() if not shot.get("bg") else ROOT / shot["bg"]
        emit = 0.62 if not shot.get("bg") else 0.7
    iw, ih = Image.open(src).size
    d = BG_DEPTH + CAM_DIST
    s = d / CAM_DIST
    W = FRAME_W * s * 1.14
    H = W * ih / iw
    if H < FRAME_H * s * 1.14:
        H = FRAME_H * s * 1.14
        W = H * iw / ih
    ob = plane("bg", W, H)
    paper = src == paper_png()
    mat, _ = image_material("bgm", img(src), emit=emit, lit=0.22 if paper else (0.5 if shot.get("bg") else 1.0))   # giấy trắng: ít ăn đèn để khỏi cháy sáng
    ob.data.materials.append(mat)
    ob.location = (0, BG_DEPTH, -H / 2)
    if shot.get("bg"):
        # phông ảnh mờ dưới lớp giấy: phủ thêm giấy bán trong suốt phía trước
        pp = paper_png()
        veil = plane("veil", W, H)
        vm, _ = image_material("veilm", img(pp), emit=0.62, lit=0.22)
        # giảm độ đục: trộn với trong suốt 30%
        nt = vm.node_tree
        mix = [n for n in nt.nodes if n.bl_idname == "ShaderNodeMixShader"][0]
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = 0.72
        link = mix.inputs["Fac"].links[0]
        nt.links.new(link.from_socket, mul.inputs[0])
        nt.links.new(mul.outputs[0], mix.inputs["Fac"])
        veil.data.materials.append(vm)
        veil.location = (0, BG_DEPTH - 0.3, -H / 2)
    # sàn bóng nhẹ: không cần, phông đứng là đủ cho kiểu diorama
    return ob


def add_lights(shot: dict):
    sc = bpy.context.scene
    key = bpy.data.lights.new("key", "AREA")
    key.energy = 2600
    key.size = 6
    key.color = (1.0, 0.95, 0.86)
    ko = bpy.data.objects.new("key", key)
    sc.collection.objects.link(ko)
    ko.location = (-5, -6, 5)
    ko.rotation_euler = (math.radians(60), 0, math.radians(-40))
    rim = bpy.data.lights.new("rim", "AREA")
    rim.energy = 900
    rim.size = 4
    rim.color = (0.75, 0.85, 1.0)
    ro = bpy.data.objects.new("rim", rim)
    sc.collection.objects.link(ro)
    ro.location = (6, 3, 4)
    ro.rotation_euler = (math.radians(70), 0, math.radians(120))


def add_camera(shot: dict, fps: int, n: int):
    sc = bpy.context.scene
    camd = bpy.data.cameras.new("cam")
    camd.lens = LENS
    camd.sensor_width = SENSOR
    camd.dof.use_dof = True
    camd.dof.aperture_fstop = 0.55
    cam = bpy.data.objects.new("cam", camd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.rotation_euler = (math.radians(90), 0, 0)
    push = shot.get("push", {"x": 0.5, "y": 0.5, "z": 0.06})
    travel = CAM_DIST * push["z"] * 0.85
    tx = (push["x"] - 0.5) * FRAME_W * push["z"] * 1.6
    tz = (0.5 - push["y"]) * FRAME_H * push["z"] * 1.6
    side = 0.22 if (ord(shot.get("id", "A")[0]) % 2) else -0.22
    for fr in range(0, n + 1):
        p = ease(fr / max(1, n))
        x = tx * p + side * (p - 0.5)
        cam.location = (x, -CAM_DIST + travel * p, tz * p)
        cam.rotation_euler = (math.radians(90), 0, math.radians(-side * 2.2 * (p - 0.5)))
        cam.keyframe_insert("location", frame=fr + 1)
        cam.keyframe_insert("rotation_euler", frame=fr + 1)
        camd.dof.focus_distance = CAM_DIST - travel * p
        camd.dof.keyframe_insert("focus_distance", frame=fr + 1)
    return travel


def add_compositor(shot: dict, fps: int):
    """Hậu kỳ: tối 4 góc (vignette), loé sáng nhẹ, chỉnh màu theo lời kể (shot I chuyển xám khi 'Không hề')."""
    sc = bpy.context.scene
    try:
        sc.use_nodes = True
        nt = sc.node_tree
    except Exception:
        return
    if nt is None:
        return
    nodes = nt.nodes
    rl = nodes.get("Render Layers") or nodes.new("CompositorNodeRLayers")
    comp = nodes.get("Composite") or nodes.new("CompositorNodeComposite")
    try:
        glare = nodes.new("CompositorNodeGlare")
        glare.glare_type = "FOG_GLOW"
        glare.quality = "MEDIUM"
        if hasattr(glare, "mix"):
            glare.mix = -0.86
        if hasattr(glare, "threshold"):
            glare.threshold = 0.92
        nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
        last = glare.outputs["Image"]
    except Exception:
        last = rl.outputs["Image"]
    if shot.get("grade"):
        hsv = nodes.new("CompositorNodeHueSat")
        nt.links.new(last, hsv.inputs["Image"])
        sat_in = hsv.inputs.get("Saturation")
        val_in = hsv.inputs.get("Value")
        for g in shot["grade"]:
            fr = int(round((g["t"] - shot["start"]) * fps)) + 1
            if sat_in is not None:
                sat_in.default_value = g["sat"]
                sat_in.keyframe_insert("default_value", frame=fr)
            if val_in is not None:
                val_in.default_value = g["bright"]
                val_in.keyframe_insert("default_value", frame=fr)
        last = hsv.outputs["Image"]
    nt.links.new(last, comp.inputs["Image"])


def build_shot(spec: dict, shot: dict, amp: list[float], out: Path, samples: int, frames: list[int] | None,
               part: tuple[int, int] = (0, 1)):
    fps = spec["fps"]
    n = int(round(shot["dur"] * fps))
    sc = reset(fps, spec["width"], spec["height"], samples)
    sc.frame_start, sc.frame_end = 1, n
    travel = add_camera(shot, fps, n)
    add_background(shot, travel)
    add_lights(shot)
    for i, c in enumerate(shot.get("chars", [])):
        add_char(c, shot, fps, n, amp, f"{shot['id']}{i}")
    for i, p in enumerate(shot.get("props", [])):
        add_prop(p, shot, fps, n, f"{shot['id']}{i}")
    add_compositor(shot, fps)
    d = out / shot["id"]
    d.mkdir(parents=True, exist_ok=True)
    todo = frames or list(range(1, n + 1))
    k, parts = part   # chia việc cho nhiều máy: máy k lấy khung có (vị trí toàn video) % parts == k
    g0 = int(round(shot["start"] * fps))
    todo = [fr for fr in todo if (g0 + fr - 1) % parts == k]
    for fr in todo:
        f = d / f"{fr:04d}.png"
        if f.exists():
            continue
        sc.frame_set(fr)
        sc.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
    print(f"Cảnh {shot['id']}: {len(todo)} khung xong", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="hybrid-test/rig-nvda60.json")
    ap.add_argument("--shots", default="")
    ap.add_argument("--out", default="out/frames")
    ap.add_argument("--amp", default="")
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--frames", default="", help="chỉ dựng vài khung để thử, vd 1,60,120")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--part", default="0/1", help="k/N: máy thứ k trong N máy (đếm từ 0)")
    a = ap.parse_args()
    part = tuple(int(x) for x in a.part.split("/"))
    spec = json.loads((ROOT / a.spec).read_text(encoding="utf-8"))
    spec["width"] = int(spec["width"] * a.scale)
    spec["height"] = int(spec["height"] * a.scale)
    amp = json.loads(Path(a.amp).read_text()) if a.amp else []
    if isinstance(amp, dict):
        amp = amp.get("amp", [])
    want = [s for s in a.shots.split(",") if s]
    frames = [int(x) for x in a.frames.split(",") if x] or None
    for shot in spec["shots"]:
        if shot["kind"] == "video" or (want and shot["id"] not in want):
            continue
        build_shot(spec, shot, amp, Path(a.out), a.samples, frames, part)
    return 0


if __name__ == "__main__":
    sys.exit(main())
