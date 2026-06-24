import bmesh
import math
from .geometry import (
    add_box, add_base, add_capital, add_arch_root,
    add_prism_column, add_spring_blocks, add_support_beam
)
from .styles import get_arch_profile

def build_3d_square_arch_mesh(bm, inner_points, thickness, depth):
    num_points = len(inner_points)
    if num_points < 2: return

    half_d = depth * 0.5
    rings = []

    for i in range(num_points):
        x, z = inner_points[i]
        
        if i == 0:
            tx = inner_points[1][0] - inner_points[0][0]
            tz = inner_points[1][1] - inner_points[0][1]
        elif i == num_points - 1:
            tx = inner_points[-1][0] - inner_points[-2][0]
            tz = inner_points[-1][1] - inner_points[-2][1]
        else:
            tx = inner_points[i+1][0] - inner_points[i-1][0]
            tz = inner_points[i+1][1] - inner_points[i-1][1]

        mag = math.sqrt(tx*tx + tz*tz)
        if mag < 1e-5: mag = 1.0
        tx /= mag
        tz /= mag

        nx, nz = -tz, tx

        v0 = bm.verts.new((x, -half_d, z))
        v1 = bm.verts.new((x, half_d, z))
        v2 = bm.verts.new((x + nx * thickness, half_d, z + nz * thickness))
        v3 = bm.verts.new((x + nx * thickness, -half_d, z + nz * thickness))
        rings.append((v0, v1, v2, v3))

    for i in range(num_points - 1):
        r1, r2 = rings[i], rings[i+1]
        bm.faces.new((r1[0], r2[0], r2[1], r1[1]))
        bm.faces.new((r1[3], r1[2], r2[2], r2[3]))
        bm.faces.new((r1[0], r1[3], r2[3], r2[0]))
        bm.faces.new((r1[1], r2[1], r2[2], r1[2]))

    bm.faces.new((rings[0][0], rings[0][1], rings[0][2], rings[0][3]))
    bm.faces.new((rings[-1][3], rings[-1][2], rings[-1][1], rings[-1][0]))

def build_support_beam_router(bm, props):
    add_support_beam(bm, props, 0.0)

def build_pillar(bm, center_x, props):
    add_base(bm, center_x, props)
    shaft_z0, shaft_z1 = props.base_height, props.stambha_height - props.capital_height

    if props.pillar_style == "ROUNDED":
        add_prism_column(bm, center_x, props.stambha_width, props.stambha_depth, shaft_z0, shaft_z1, 32)
    elif props.pillar_style == "FLUTED":
        add_prism_column(bm, center_x, props.stambha_width, props.stambha_depth, shaft_z0, shaft_z1, 64, True, props.flute_count, props.flute_depth)
    else:
        add_box(bm, center_x - props.stambha_width * 0.5, center_x + props.stambha_width * 0.5, 
                -props.stambha_depth * 0.5, props.stambha_depth * 0.5, shaft_z0, shaft_z1)

    add_capital(bm, center_x, props)

def build_arch(bm, props, center_x):
    add_spring_blocks(bm, props, center_x)
    add_arch_root(bm, props, center_x)

    inner = [(x + center_x, z) for x, z in get_arch_profile(props)]
    build_3d_square_arch_mesh(bm, inner, props.thickness, props.depth)

def build_full(bm, props):
    half = props.width * 0.5 + props.stambha_width * 0.5
    build_pillar(bm, -half, props)
    build_pillar(bm, half, props)
    
    if props.enable_support_beam:
        build_support_beam_router(bm, props)
        
    build_arch(bm, props, 0.0)

def build_frame_only(bm, props):
    fw, bh, d = props.frame_width, props.frame_beam_height, props.depth * 0.5
    h, w = props.stambha_height, props.width

    add_box(bm, -w * 0.5 - fw, -w * 0.5, -d, d, 0, h + bh)
    add_box(bm, w * 0.5, w * 0.5 + fw, -d, d, 0, h + bh)
    if props.enable_support_beam:
        add_box(bm, -w * 0.5, w * 0.5, -d, d, h, h + bh)

    build_arch(bm, props, 0.0)

def build_arch_only(bm, props):
    build_arch(bm, props, 0.0)

def build_multi(bm, props):
    pitch = props.width + props.gap_between_arches
    start = -(props.arch_count - 1) * pitch * 0.5
    d = props.depth * 0.5

    for i in range(props.arch_count):
        build_arch(bm, props, start + i * pitch)

    if props.frame_type == "FULL":
        half_w = props.width * 0.5
        half_sw = props.stambha_width * 0.5
        
        leftmost_pillar_x = start - half_w - half_sw
        rightmost_pillar_x = start + (props.arch_count - 1) * pitch + half_w + half_sw

        if props.multi_stambha_mode == "SEPARATE":
            for i in range(props.arch_count):
                cx = start + i * pitch
                build_pillar(bm, cx - (half_w + half_sw), props)
                build_pillar(bm, cx + (half_w + half_sw), props)
        else:
            build_pillar(bm, leftmost_pillar_x, props)
            build_pillar(bm, rightmost_pillar_x, props)
            for i in range(props.arch_count - 1):
                shared_x = start + (i + 0.5) * pitch
                build_pillar(bm, shared_x, props)

        if props.enable_support_beam:
            z0, z1 = props.stambha_height - 0.06, props.stambha_height + 0.06
            add_box(bm, leftmost_pillar_x - half_sw, rightmost_pillar_x + half_sw, -d, d, z0, z1)

    elif props.frame_type == "FRAME_ONLY":
        fw, bh = props.frame_width, props.frame_beam_height
        h = props.stambha_height
        
        left_edge = start - props.width * 0.5
        right_edge = start + (props.arch_count - 1) * pitch + props.width * 0.5

        add_box(bm, left_edge - fw, left_edge, -d, d, 0, h + bh)
        add_box(bm, right_edge, right_edge + fw, -d, d, 0, h + bh)
        
        if props.enable_support_beam:
            add_box(bm, left_edge, right_edge, -d, d, h, h + bh)

def rebuild_mesh(context, obj):
    props = obj.arch_props
    mesh = obj.data
    mesh.clear_geometry()
    bm = bmesh.new()

    if props.mode == "MULTI":
        build_multi(bm, props)
    else:
        if props.frame_type == "FULL": build_full(bm, props)
        elif props.frame_type == "FRAME_ONLY": build_frame_only(bm, props)
        else: build_arch_only(bm, props)

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()