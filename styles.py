import math

def build_roman_arch(width, rise, spring_z, segments):
    radius = width * 0.5
    return [(radius * math.cos(math.pi - (math.pi * i / segments)), spring_z + radius * math.sin(math.pi - (math.pi * i / segments))) for i in range(segments + 1)]

def build_gothic_arch(width, rise, spring_z, segments):
    half = width * 0.5
    return [(-half + width * (i/segments), spring_z + rise * (math.sin(math.pi * (i/segments)) ** 0.65)) for i in range(segments + 1)]

def build_bengali_arch(width, rise, spring_z, segments):
    points, top, flat = [], spring_z + rise * 0.82, width * 0.18
    for i in range(segments + 1):
        x = -width * 0.5 + width * (i / segments)
        ax = abs(x)
        z = top if ax < flat else spring_z + (top - spring_z) * (math.cos(((ax - flat) / max(0.001, width * 0.5 - flat)) * math.pi * 0.5) ** 0.5)
        points.append((x, z))
    return points

def build_mughal_arch(width, rise, spring_z, segments, cusps, cusp_depth, sharpness, shoulder_height):
    points, half, crown_zone = [], width * 0.5, 0.18
    for i in range(segments + 1):
        t = i / segments
        x = -half + width * t
        base = spring_z + rise * (math.sin(math.pi * t) ** 0.72)
        z = max(spring_z + rise * shoulder_height, base - (rise * cusp_depth * (abs(math.sin(cusps * math.pi * t)) ** sharpness)))
        
        center = abs(t - 0.5)
        if center < crown_zone: z += rise * 0.12 * (1 - center / crown_zone)
        points.append((x, z))
    return points

def build_rajasthani_arch(width, rise, spring_z, segments):
    points = []
    for i in range(segments + 1):
        t = i / segments
        x = -width * 0.5 + width * t
        z = spring_z + rise * (math.sin(math.pi * t) ** 0.58) + rise * 0.10 * (math.sin(math.pi * 4 * t) ** 2)
        if abs(t - 0.5) < 0.08: z += rise * 0.18
        points.append((x, z))
    return points

def build_bishnupuri_arch(width, rise, spring_z, segments):
    return [(-width * 0.5 + width * (i/segments), spring_z + rise * (math.sin(math.pi * (i/segments)) ** 0.85) + rise * 0.04 * (math.cos(math.pi * 3 * (i/segments))) + rise * 0.02 * (math.cos(math.pi * 8 * (i/segments)))) for i in range(segments + 1)]

def get_arch_profile(props):
    w, r, sz, seg, style = props.width, props.height, props.stambha_height, props.arch_segments, props.arch_style

    if style == "ROMAN": return build_roman_arch(w, r, sz, seg)
    if style == "GOTHIC": return build_gothic_arch(w, r, sz, seg)
    if style == "RAJASTHANI": return build_rajasthani_arch(w, r, sz, seg)
    if style == "BISHNUPURI": return build_bishnupuri_arch(w, r, sz, seg)
    
    if style == "MUGHAL":
        cusps, depth = props.mughal_cusps_count, props.mughal_cusp_depth
        sharp, shoulder = props.mughal_cusp_sharpness, props.mughal_shoulder_height
        
        if props.mughal_window_style == "NAUBAT_KHANA":
            shoulder *= 0.5
            depth *= 0.8
        elif props.mughal_window_style == "THAKUR_DALAN":
            cusps = int(cusps * 1.5)
            sharp *= 1.2
        elif props.mughal_window_style == "INDO_SARACENIC":
            sharp *= 1.5
            shoulder *= 1.2
            
        return build_mughal_arch(w, r, sz, seg, cusps, depth, sharp, shoulder)
        
    return build_bengali_arch(w, r, sz, seg)