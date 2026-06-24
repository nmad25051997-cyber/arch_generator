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
    """Creates a sloped/tapering rectangular block for pyramid steps."""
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

def add_prism_column(bm, center_x, width, depth, z0, z1, sides=32, fluted=False, flute_count=8, flute_depth=0.1):
    rx, ry = width * 0.5, depth * 0.5
    bottom, top = [], []

    for i in range(sides):
        theta = 2 * math.pi * i / sides
        flute_factor = 1.0
        if fluted:
            flute_factor -= flute_depth * (0.5 + 0.5 * math.cos(theta * flute_count))

        x = center_x + math.cos(theta) * rx * flute_factor
        y = math.sin(theta) * ry * flute_factor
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

def add_tapered_prism(bm, center_x, w0, d0, w1, d1, z0, z1, sides=32):
    """Creates a smooth circular tube that transitions between two different widths (tapered cylinder)."""
    rx0, ry0 = w0 * 0.5, d0 * 0.5
    rx1, ry1 = w1 * 0.5, d1 * 0.5
    bottom, top = [], []

    for i in range(sides):
        theta = 2 * math.pi * i / sides
        bottom.append(bm.verts.new((center_x + math.cos(theta) * rx0, math.sin(theta) * ry0, z0)))
        top.append(bm.verts.new((center_x + math.cos(theta) * rx1, math.sin(theta) * ry1, z1)))

    try: bm.faces.new(tuple(reversed(bottom)))
    except: pass
    try: bm.faces.new(tuple(top))
    except: pass

    for i in range(sides):
        j = (i + 1) % sides
        try: bm.faces.new((bottom[i], bottom[j], top[j], top[i]))
        except: pass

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
            
            z0 = i * step_h
            z1 = (i + 1) * step_h
            add_prism_column(bm, center_x, target_w, target_d, z0, z1, sides=props.trim_resolution)
            
    elif props.base_style == "PYRAMID":
        steps = props.base_step_count
        step_h = h / steps
        for i in range(steps):
            t0 = i / steps
            t1 = (i + 1) / steps
            
            w0 = w * (1.0 - t0) + (sw * 1.1) * t0
            d0 = props.base_depth * (1.0 - t0) + (sd * 1.1) * t0
            w1 = w * (1.0 - t1) + (sw * 1.1) * t1
            d1 = props.base_depth * (1.0 - t1) + (sd * 1.1) * t1
            
            z0 = i * step_h
            z1 = (i + 1) * step_h
            add_tapered_box(bm, center_x, 0, w0, d0, w1, d1, z0, z1)
            
    elif props.base_style == "ATTIC":
        # Square Plinth Base
        ph = h * props.base_attic_plinth_ratio
        add_box(bm, center_x - w * 0.5, center_x + w * 0.5, -bd, bd, 0, ph)
        
        # Smooth Torus and Scotia rings generated parametrically via sine waves
        ring_h = h - ph
        steps = 16 # Vertical curve resolution
        
        def get_attic_radius(t):
            base_r = sw * 1.05
            if t < 0.4:
                # Lower Convex Torus Ring
                lt = t / 0.4
                return base_r + (w * 0.95 - base_r) * props.base_attic_torus_bulge * math.sin(lt * math.pi)
            elif t < 0.7:
                # Concave Scotia Groove
                st = (t - 0.4) / 0.3
                return base_r - (sw * 0.2) * props.base_attic_scotia_depth * math.sin(st * math.pi)
            else:
                # Upper Convex Torus Ring
                ut = (t - 0.7) / 0.3
                return base_r + (w * 0.8 - base_r) * props.base_attic_torus_bulge * math.sin(ut * math.pi)

        for i in range(steps):
            t0 = i / steps
            t1 = (i + 1) / steps
            
            w0 = get_attic_radius(t0)
            w1 = get_attic_radius(t1)
            ratio = props.base_depth / w if w > 0 else 1.0
            
            z0 = ph + t0 * ring_h
            z1 = ph + t1 * ring_h
            add_tapered_prism(bm, center_x, w0, w0 * ratio, w1, w1 * ratio, z0, z1, sides=props.trim_resolution)
            
    elif props.base_style == "PADMA":
        steps = 8
        for i in range(steps):
            t0 = i / steps
            t1 = (i + 1) / steps
            factor0 = 1.0 + 0.35 * math.sin(t0 * math.pi)
            factor1 = 1.0 + 0.35 * math.sin(t1 * math.pi)
            
            w0, d0 = sw * factor0 * (w / sw * 0.6), sd * factor0 * (props.base_depth / sd * 0.6)
            w1, d1 = sw * factor1 * (w / sw * 0.6), sd * factor1 * (props.base_depth / sd * 0.6)
            
            if i == steps - 1:
                w1, d1 = sw, sd
                
            # Upgraded from tapered box to pure circular tapering prism!
            add_tapered_prism(bm, center_x, w0, d0, w1, d1, h * t0, h * t1, sides=props.trim_resolution)
            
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
            
            z0 = i * step_h
            z1 = (i + 1) * step_h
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
            
            z0 = z_bottom + i * step_h
            z1 = z_bottom + (i + 1) * step_h
            add_prism_column(bm, center_x, target_w, target_d, z0, z1, sides=props.trim_resolution)
            
    elif props.capital_style == "PYRAMID":
        steps = props.capital_step_count
        step_h = ch / steps
        for i in range(steps):
            t0 = i / steps
            t1 = (i + 1) / steps
            
            w0 = (sw * 1.1) * (1.0 - t0) + w * t0
            d0 = (sd * 1.1) * (1.0 - t0) + props.capital_depth * t0
            w1 = (sw * 1.1) * (1.0 - t1) + w * t1
            d1 = (sd * 1.1) * (1.0 - t1) + props.capital_depth * t1
            
            z0 = z_bottom + i * step_h
            z1 = z_bottom + (i + 1) * step_h
            add_tapered_box(bm, center_x, 0, w0, d0, w1, d1, z0, z1)
            
    elif props.capital_style == "AMALAKA":
        add_prism_column(bm, center_x, sw * 1.1, sd * 1.1, z_bottom, z_bottom + ch * 0.2, sides=props.trim_resolution)
        mid_z0 = z_bottom + ch * 0.2
        mid_z1 = z_top - ch * 0.2
        add_prism_column(bm, center_x, w * 1.2, props.capital_depth * 1.2, mid_z0, mid_z1, sides=props.trim_resolution, 
                         fluted=True, flute_count=16, flute_depth=0.15)
        add_box(bm, center_x - w * 0.45, center_x + w * 0.45, -cd * 0.9, cd * 0.9, mid_z1, z_top)
        
    elif props.capital_style == "IONIC":
        add_prism_column(bm, center_x, sw * 1.15, sd * 1.15, z_bottom, z_bottom + ch * 0.25, sides=props.trim_resolution)
        add_box(bm, center_x - w * 0.4, center_x + w * 0.4, -cd * 0.9, cd * 0.9, z_bottom + ch * 0.25, z_top - ch * 0.2)
        add_box(bm, center_x - w * 0.55, center_x - w * 0.3, -cd * 1.1, cd * 1.1, z_bottom + ch * 0.3, z_top - ch * 0.1)
        add_box(bm, center_x + w * 0.3, center_x + w * 0.55, -cd * 1.1, cd * 1.1, z_bottom + ch * 0.3, z_top - ch * 0.1)
        add_box(bm, center_x - w * 0.5, center_x + w * 0.5, -cd, cd, z_top - ch * 0.2, z_top)
        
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
            
            z0 = z_bottom + i * step_h
            z1 = z_bottom + (i + 1) * step_h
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