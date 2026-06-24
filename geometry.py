import math
import bmesh

def add_box(bm, x0, x1, y0, y1, z0, z1):
    verts = [
        bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)),
        bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0)),
        bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)),
        bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1))
    ]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    for face in faces:
        try: bm.faces.new([verts[i] for i in face])
        except: pass

def add_tapered_box(bm, cx, cy, w0, d0, w1, d1, z0, z1):
    hw0, hd0 = w0 * 0.5, d0 * 0.5
    hw1, hd1 = w1 * 0.5, d1 * 0.5
    verts = [
        bm.verts.new((cx - hw0, cy - hd0, z0)), bm.verts.new((cx + hw0, cy - hd0, z0)),
        bm.verts.new((cx + hw0, cy + hd0, z0)), bm.verts.new((cx - hw0, cy + hd0, z0)),
        bm.verts.new((cx - hw1, cy - hd1, z1)), bm.verts.new((cx + hw1, cy - hd1, z1)),
        bm.verts.new((cx + hw1, cy + hd1, z1)), bm.verts.new((cx - hw1, cy + hd1, z1))
    ]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    for face in faces:
        try: bm.faces.new([verts[i] for i in face])
        except: pass

def add_prism_column(bm, center_x, width, depth, z0, z1, sides=32, fluted=False, flute_count=8, flute_depth=0.1, cy=0):
    rx, ry = width * 0.5, depth * 0.5
    bottom, top = [], []
    for i in range(sides):
        theta = 2 * math.pi * i / sides
        flute_factor = 1.0
        if fluted: flute_factor -= flute_depth * (0.5 + 0.5 * math.cos(theta * flute_count))
        x = center_x + math.cos(theta) * rx * flute_factor
        y = cy + math.sin(theta) * ry * flute_factor
        bottom.append(bm.verts.new((x, y, z0)))
        top.append(bm.verts.new((x, y, z1)))
    try: bm.faces.new(tuple(reversed(bottom)))
    except: pass
    try: bm.faces.new(tuple(top))
    except: pass
    for i in range(sides):
        j = (i + 1) % sides
        try: bm.faces.new((bottom[i], bottom[j], top[j], top[i]))
        except: pass

def add_tapered_prism(bm, center_x, w0, d0, w1, d1, z0, z1, sides=32, cy=0):
    rx0, ry0 = w0 * 0.5, d0 * 0.5
    rx1, ry1 = w1 * 0.5, d1 * 0.5
    bottom, top = [], []
    for i in range(sides):
        theta = 2 * math.pi * i / sides
        bottom.append(bm.verts.new((center_x + math.cos(theta) * rx0, cy + math.sin(theta) * ry0, z0)))
        top.append(bm.verts.new((center_x + math.cos(theta) * rx1, cy + math.sin(theta) * ry1, z1)))
    try: bm.faces.new(tuple(reversed(bottom)))
    except: pass
    try: bm.faces.new(tuple(top))
    except: pass
    for i in range(sides):
        j = (i + 1) % sides
        try: bm.faces.new((bottom[i], bottom[j], top[j], top[i]))
        except: pass

def add_horizontal_cylinder(bm, cx, cy, cz, radius, depth, sides=32):
    half_d = depth * 0.5
    front, back = [], []
    for i in range(sides):
        theta = 2 * math.pi * i / sides
        px = cx + math.cos(theta) * radius
        pz = cz + math.sin(theta) * radius
        front.append(bm.verts.new((px, cy - half_d, pz)))
        back.append(bm.verts.new((px, cy + half_d, pz)))
    try: bm.faces.new(tuple(reversed(front)))
    except: pass
    try: bm.faces.new(tuple(back))
    except: pass
    for i in range(sides):
        j = (i + 1) % sides
        try: bm.faces.new((front[i], front[j], back[j], back[i]))
        except: pass

def add_padma_layer(bm, center_x, w0, d0, w1, d1, z0, z1, sides, petals, depth, fade0, fade1):
    rx0, ry0 = w0 * 0.5, d0 * 0.5
    rx1, ry1 = w1 * 0.5, d1 * 0.5
    bottom, top = [], []
    for i in range(sides):
        theta = 2 * math.pi * i / sides
        petal_shape = abs(math.sin(theta * petals * 0.5)) ** 1.2
        bump = depth * petal_shape
        f0, f1 = 1.0 + bump * fade0, 1.0 + bump * fade1
        bottom.append(bm.verts.new((center_x + math.cos(theta) * rx0 * f0, math.sin(theta) * ry0 * f0, z0)))
        top.append(bm.verts.new((center_x + math.cos(theta) * rx1 * f1, math.sin(theta) * ry1 * f1, z1)))
    try: bm.faces.new(tuple(reversed(bottom)))
    except: pass
    try: bm.faces.new(tuple(top))
    except: pass
    for i in range(sides):
        j = (i + 1) % sides
        try: bm.faces.new((bottom[i], bottom[j], top[j], top[i]))
        except: pass

def add_manifold_shaft(bm, cx, cy, width, depth, z0, z1, sides=32, steps=1, fluted=False, flute_count=8, flute_depth=0.1, convex=False, profile_func=None):
    """Universal algorithm to sweep, twist, and scale a perfect column shaft vertically without internal geometry."""
    rx, ry = width * 0.5, depth * 0.5
    rings = []

    for step in range(steps + 1):
        t = step / steps if steps > 0 else 0
        sz = z0 + (z1 - z0) * t
        
        scale_x, scale_y, rot, ox, oy = 1.0, 1.0, 0.0, 0.0, 0.0
        if profile_func:
            scale_x, scale_y, rot, ox, oy = profile_func(t)

        ring_verts = []
        for i in range(sides):
            theta = 2 * math.pi * i / sides
            
            f_factor = 1.0
            if fluted:
                wave = (0.5 + 0.5 * math.cos(theta * flute_count))
                f_factor = f_factor + flute_depth * wave if convex else f_factor - flute_depth * wave

            lx = math.cos(theta) * rx * f_factor * scale_x
            ly = math.sin(theta) * ry * f_factor * scale_y

            rx_rot = lx * math.cos(rot) - ly * math.sin(rot)
            ry_rot = lx * math.sin(rot) + ly * math.cos(rot)

            px, py = cx + ox + rx_rot, cy + oy + ry_rot
            ring_verts.append(bm.verts.new((px, py, sz)))
        rings.append(ring_verts)

    try: bm.faces.new(tuple(reversed(rings[0])))
    except: pass
    try: bm.faces.new(tuple(rings[-1]))
    except: pass
    
    for step in range(steps):
        for i in range(sides):
            j = (i + 1) % sides
            try: bm.faces.new((rings[step][i], rings[step][j], rings[step+1][j], rings[step+1][i]))
            except: pass

def add_stambha_shaft(bm, center_x, props):
    """Master router for generating all 11 World Pillar Styles."""
    h = props.stambha_height
    w = props.stambha_width
    d = props.stambha_depth
    res = props.trim_resolution
    style = props.pillar_style

    if style == "FLAT":
        add_box(bm, center_x - w/2, center_x + w/2, -d/2, d/2, 0, h)
        
    elif style == "ROUNDED":
        add_manifold_shaft(bm, center_x, 0, w, d, 0, h, sides=res)
        
    elif style == "FLUTED":
        add_manifold_shaft(bm, center_x, 0, w, d, 0, h, sides=res, fluted=True, flute_count=props.flute_count, flute_depth=props.flute_depth)
        
    elif style == "REED":
        # Bundled Papyrus - convex fluting pushing outwards
        add_manifold_shaft(bm, center_x, 0, w, d, 0, h, sides=res, fluted=True, flute_count=props.flute_count, flute_depth=props.flute_depth, convex=True)
        
    elif style == "TUSCAN":
        # Entasis smooth outward bulge
        def tuscan_prof(t):
            b = 1.0 + math.sin(t * math.pi) * props.pillar_entasis_bulge
            return b, b, 0, 0, 0
        add_manifold_shaft(bm, center_x, 0, w, d, 0, h, sides=res, steps=16, profile_func=tuscan_prof)
        
    elif style == "SOLOMONIC":
        # Baroque twisted corkscrew
        def solomonic_prof(t):
            return 1.0, 1.0, t * props.pillar_solomonic_twists * 2 * math.pi, 0, 0
        add_manifold_shaft(bm, center_x, 0, w, d, 0, h, sides=res, steps=32, fluted=True, flute_count=props.flute_count, flute_depth=props.flute_depth, profile_func=solomonic_prof)
        
    elif style == "HOYSALA":
        # Lathe-turned sharp horizontal stone rings
        def hoysala_prof(t):
            b = 1.0 + math.sin(t * props.pillar_hoysala_rings * math.pi * 2) * 0.1
            return b, b, 0, 0, 0
        add_manifold_shaft(bm, center_x, 0, w, d, 0, h, sides=res, steps=props.pillar_hoysala_rings * 8, profile_func=hoysala_prof)
        
    elif style == "COMPOUND":
        # Gothic Pier - central core with smaller orbiting cylinders
        add_manifold_shaft(bm, center_x, 0, w*0.7, d*0.7, 0, h, sides=res)
        for i in range(4):
            theta = i * math.pi / 2
            ox, oy = math.cos(theta) * (w * 0.45), math.sin(theta) * (d * 0.45)
            add_manifold_shaft(bm, center_x + ox, oy, w*0.35, d*0.35, 0, h, sides=16)
            
    elif style == "ALHAMBRA":
        # Moorish super slender twin pillars
        add_manifold_shaft(bm, center_x - w*0.3, 0, w*0.45, d*0.45, 0, h, sides=res)
        add_manifold_shaft(bm, center_x + w*0.3, 0, w*0.45, d*0.45, 0, h, sides=res)
        
    elif style == "DRAVIDIAN":
        # Square structural base transitioning to octagonal middle
        h1, h2 = h * 0.33, h * 0.66
        add_box(bm, center_x - w/2, center_x + w/2, -d/2, d/2, 0, h1)
        add_manifold_shaft(bm, center_x, 0, w*1.05, d*1.05, h1, h2, sides=8) 
        add_box(bm, center_x - w/2, center_x + w/2, -d/2, d/2, h2, h)
        
    elif style == "YALI":
        # Abstract block representation of a rearing beast bracket on the front (+Y axis)
        add_box(bm, center_x - w/2, center_x + w/2, -d/2, d/2, 0, h) 
        add_box(bm, center_x - w*0.3, center_x + w*0.3, d/2, d*1.1, h*0.2, h*0.8) 
        add_box(bm, center_x - w*0.4, center_x + w*0.4, d/2, d*1.4, h*0.5, h*0.75)


def add_base(bm, center_x, props):
    h, w = props.base_height, props.base_width
    bd = props.base_depth * 0.5
    sw, sd = props.stambha_width, props.stambha_depth

    if props.base_style == "CIRCULAR":
        steps = props.base_step_count
        step_h = h / steps
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0.0
            target_w = w * (1.0 - t) + (sw * 1.1) * t
            target_d = props.base_depth * (1.0 - t) + (sd * 1.1) * t
            z0, z1 = i * step_h, (i + 1) * step_h
            add_prism_column(bm, center_x, target_w, target_d, z0, z1, sides=props.trim_resolution)
            
    elif props.base_style == "PYRAMID":
        steps = props.base_step_count
        step_h = h / steps
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            w0, d0 = w * (1.0 - t0) + (sw * 1.1) * t0, props.base_depth * (1.0 - t0) + (sd * 1.1) * t0
            w1, d1 = w * (1.0 - t1) + (sw * 1.1) * t1, props.base_depth * (1.0 - t1) + (sd * 1.1) * t1
            z0, z1 = i * step_h, (i + 1) * step_h
            add_tapered_box(bm, center_x, 0, w0, d0, w1, d1, z0, z1)
            
    elif props.base_style == "ATTIC":
        ph = h * props.base_attic_plinth_ratio
        add_box(bm, center_x - w * 0.5, center_x + w * 0.5, -bd, bd, 0, ph)
        ring_h, steps = h - ph, 16
        
        def get_attic_radius(t):
            base_r = sw * 1.05
            if t < 0.4: return base_r + (w * 0.95 - base_r) * props.base_attic_torus_bulge * math.sin((t / 0.4) * math.pi)
            elif t < 0.7: return base_r - (sw * 0.2) * props.base_attic_scotia_depth * math.sin(((t - 0.4) / 0.3) * math.pi)
            else: return base_r + (w * 0.8 - base_r) * props.base_attic_torus_bulge * math.sin(((t - 0.7) / 0.3) * math.pi)

        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            w0, w1 = get_attic_radius(t0), get_attic_radius(t1)
            ratio = props.base_depth / w if w > 0 else 1.0
            z0, z1 = ph + t0 * ring_h, ph + t1 * ring_h
            add_tapered_prism(bm, center_x, w0, w0 * ratio, w1, w1 * ratio, z0, z1, sides=props.trim_resolution)
            
    elif props.base_style == "PADMA":
        steps = 16 
        sides = max(32, props.padma_petals * 4) 
        plinth_h = h * 0.15
        add_prism_column(bm, center_x, w, props.base_depth, 0, plinth_h, sides=sides)
        padma_h = h - plinth_h
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            s0 = 0.5 - 0.5 * math.cos(t0 * math.pi)
            s1 = 0.5 - 0.5 * math.cos(t1 * math.pi)
            w0, d0 = w * (1.0 - s0) + sw * s0, props.base_depth * (1.0 - s0) + sd * s0
            w1, d1 = w * (1.0 - s1) + sw * s1, props.base_depth * (1.0 - s1) + sd * s1
            fade0, fade1 = 1.0 - t0, 1.0 - t1
            z0, z1 = plinth_h + t0 * padma_h, plinth_h + t1 * padma_h
            add_padma_layer(bm, center_x, w0, d0, w1, d1, z0, z1, sides, props.padma_petals, props.padma_depth, fade0, fade1)
            
    elif props.base_style == "EGYPTIAN":
        add_prism_column(bm, center_x, w * 1.1, props.base_depth * 1.1, 0, h * 0.8, sides=props.trim_resolution)
        add_tapered_prism(bm, center_x, w * 1.1, props.base_depth * 1.1, sw, sd, h * 0.8, h, sides=props.trim_resolution)
        
    else: # SQUARE
        steps = props.base_step_count
        step_h = h / steps
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0.0
            target_w = w * (1.0 - t) + (sw * 1.1) * t
            target_d = props.base_depth * (1.0 - t) + (sd * 1.1) * t
            z0, z1 = i * step_h, (i + 1) * step_h
            add_box(bm, center_x - target_w * 0.5, center_x + target_w * 0.5, -target_d * 0.5, target_d * 0.5, z0, z1)


def add_capital(bm, center_x, props):
    z_top = props.stambha_height
    z_bottom = z_top - props.capital_height
    ch = props.capital_height
    
    w = props.capital_width
    sw, sd = props.stambha_width, props.stambha_depth
    cd = props.capital_depth * 0.5

    if props.capital_style == "CIRCULAR":
        steps = props.capital_step_count
        step_h = ch / steps
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 1.0
            target_w = (sw * 1.1) * (1.0 - t) + w * t
            target_d = (sd * 1.1) * (1.0 - t) + props.capital_depth * t
            z0, z1 = z_bottom + i * step_h, z_bottom + (i + 1) * step_h
            add_prism_column(bm, center_x, target_w, target_d, z0, z1, sides=props.trim_resolution)
            
    elif props.capital_style == "PYRAMID":
        steps = props.capital_step_count
        step_h = ch / steps
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            w0, d0 = (sw * 1.1) * (1.0 - t0) + w * t0, (sd * 1.1) * (1.0 - t0) + props.capital_depth * t0
            w1, d1 = (sw * 1.1) * (1.0 - t1) + w * t1, (sd * 1.1) * (1.0 - t1) + props.capital_depth * t1
            z0, z1 = z_bottom + i * step_h, z_bottom + (i + 1) * step_h
            add_tapered_box(bm, center_x, 0, w0, d0, w1, d1, z0, z1)
            
    elif props.capital_style == "AMALAKA":
        add_prism_column(bm, center_x, sw * 1.1, sd * 1.1, z_bottom, z_bottom + ch * 0.2, sides=props.trim_resolution)
        mid_z0, mid_z1 = z_bottom + ch * 0.2, z_top - ch * 0.2
        add_prism_column(bm, center_x, w * 1.2, props.capital_depth * 1.2, mid_z0, mid_z1, sides=props.trim_resolution, 
                         fluted=True, flute_count=16, flute_depth=0.15)
        add_box(bm, center_x - w * 0.45, center_x + w * 0.45, -cd * 0.9, cd * 0.9, mid_z1, z_top)

    elif props.capital_style == "PADMA":
        steps = 16
        sides = max(32, props.padma_petals * 4)
        abacus_h = ch * 0.15
        padma_h = ch - abacus_h
        add_box(bm, center_x - w * 0.45, center_x + w * 0.45, -cd * 0.9, cd * 0.9, z_top - abacus_h, z_top)
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            s0 = 0.5 - 0.5 * math.cos(t0 * math.pi)
            s1 = 0.5 - 0.5 * math.cos(t1 * math.pi)
            w0, d0 = sw * (1.0 - s0) + w * 0.9 * s0, sd * (1.0 - s0) + props.capital_depth * 0.9 * s0
            w1, d1 = sw * (1.0 - s1) + w * 0.9 * s1, sd * (1.0 - s1) + props.capital_depth * 0.9 * s1
            fade0, fade1 = t0, t1
            z0, z1 = z_bottom + t0 * padma_h, z_bottom + t1 * padma_h
            add_padma_layer(bm, center_x, w0, d0, w1, d1, z0, z1, sides, props.padma_petals, props.padma_depth, fade0, fade1)
        
    elif props.capital_style == "IONIC":
        res = props.trim_resolution
        neck_h = ch * 0.15
        add_prism_column(bm, center_x, sw * 1.15, sd * 1.15, z_bottom, z_bottom + neck_h, sides=res)
        
        echinus_w = w * 0.8 * props.capital_ionic_cushion_bulge
        echinus_d = props.capital_depth * 0.85
        add_tapered_prism(bm, center_x, sw * 1.15, sd * 1.15, echinus_w, echinus_d, z_bottom + neck_h, z_top - ch * 0.15, sides=res)
        
        v_rad = (ch * 0.35) * props.capital_ionic_volute_scale
        v_ext = (w * 0.45) * props.capital_ionic_scroll_extension
        v_depth = props.capital_depth * 1.05
        v_cz = z_top - ch * 0.35 
        
        add_horizontal_cylinder(bm, center_x - v_ext, 0, v_cz, v_rad, v_depth, sides=res)
        add_horizontal_cylinder(bm, center_x + v_ext, 0, v_cz, v_rad, v_depth, sides=res)
        add_box(bm, center_x - v_ext, center_x + v_ext, -v_depth * 0.4, v_depth * 0.4, v_cz - v_rad * 0.6, v_cz + v_rad * 0.8)
        add_box(bm, center_x - w * 0.5, center_x + w * 0.5, -cd, cd, z_top - ch * 0.15, z_top)
        
    elif props.capital_style == "DOUGONG":
        h_step = ch / 4
        add_box(bm, center_x - sw * 0.6, center_x + sw * 0.6, -sd * 0.6, sd * 0.6, z_bottom, z_bottom + h_step)
        add_box(bm, center_x - w * 0.4, center_x + w * 0.4, -sd * 0.7, sd * 0.7, z_bottom + h_step, z_bottom + h_step * 2)
        add_box(bm, center_x - w * 0.45, center_x + w * 0.45, -cd * 0.85, cd * 0.85, z_bottom + h_step * 2, z_bottom + h_step * 3)
        add_box(bm, center_x - w * 0.55, center_x + w * 0.55, -cd, cd, z_bottom + h_step * 3, z_top)
        
    else: # SQUARE
        steps = props.capital_step_count
        step_h = ch / steps
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 1.0
            target_w = (sw * 1.1) * (1.0 - t) + w * t
            target_d = (sd * 1.1) * (1.0 - t) + props.capital_depth * t
            z0, z1 = z_bottom + i * step_h, z_bottom + (i + 1) * step_h
            add_box(bm, center_x - target_w * 0.5, center_x + target_w * 0.5, -target_d * 0.5, target_d * 0.5, z0, z1)

def add_spring_blocks(bm, props, center_x):
    if not props.enable_spring_block: return
    hw, bw, d = props.width * 0.5, props.spring_block_width, props.depth * 0.5
    z0, z1 = props.stambha_height, props.stambha_height + props.spring_block_height
    add_box(bm, center_x - hw - bw, center_x - hw, -d, d, z0, z1)
    add_box(bm, center_x + hw, center_x + hw + bw, -d, d, z0, z1)

def add_support_beam(bm, props, center_x):
    d = props.depth * 0.5
    z0, z1 = props.stambha_height - 0.06, props.stambha_height + 0.06
    w, sw = props.width * 0.5, props.stambha_width * 0.5
    add_box(bm, center_x - w - sw, center_x + w + sw, -d, d, z0, z1)

def add_arch_root(bm, props, center_x):
    if not props.enable_arch_root: return
    hw, rw, rh = props.width * 0.5, props.arch_root_width, props.arch_root_height
    d, z0 = props.depth * 0.5, props.stambha_height
    add_box(bm, center_x - hw - rw, center_x - hw, -d, d, z0, z0 + rh)
    add_box(bm, center_x + hw, center_x + hw + rw, -d, d, z0, z0 + rh)