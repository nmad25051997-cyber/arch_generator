import bpy
from bpy.types import PropertyGroup
from bpy.props import (
    BoolProperty,
    EnumProperty,
    FloatProperty,
    IntProperty
)

def update_callback(self, context):
    """Triggers the real-time procedural reconstruction loop on value changes."""
    obj = self.id_data  
    if obj and obj.get("arch_mansion_generator_object"):
        try:
            from .builders import rebuild_mesh
            rebuild_mesh(context, obj)
        except Exception as e:
            print(f"Arch Generator Error: {e}")

class ArchProperties(PropertyGroup):
    mode: EnumProperty(
        name="Mode",
        items=[
            ("SINGLE", "Single Arch", "Generate a single architectural bay"),
            ("MULTI", "Multi Arch Array", "Generate an aligned continuous row of structural bays")
        ],
        default="SINGLE",
        update=update_callback
    )

    frame_type: EnumProperty(
        name="Frame Type",
        items=[
            ("FULL", "Full Structural", "Pillar Assembly + Arch Profile + Pillar Assembly"),
            ("FRAME_ONLY", "Outer Frame Only", "Simple flat square side framing containment blocks"),
            ("ARCH_ONLY", "Pure Arch Only", "Isolate the floating arch extrusion alone")
        ],
        default="FULL",
        update=update_callback
    )

    arch_style: EnumProperty(
        name="Architecture Style",
        items=[
            ("BENGALI", "Bengali (Chala Curve)", "Traditional organic curved rooflines of Bengal"),
            ("MUGHAL", "Mughal (Multi-Cusped)", "Classic imperial multi-lobed crowned openings"),
            ("RAJASTHANI", "Rajasthani (Ornate Flared)", "Flared ornate profiles with sharp accent crowns"),
            ("BISHNUPURI", "Bishnupuri (Terracotta Rippled)", "Complex historical layered terracotta wave structures"),
            ("ROMAN", "Roman (Semi-Circular)", "Perfect mathematical continuous half-circle opening"),
            ("GOTHIC", "Gothic (Pointed Equilateral)", "Clean structural pointed peak architecture"),
            ("HORSESHOE", "Horseshoe (Moorish)", "Striking circular arch that pinches inward at the base"),
            ("OGEE", "Ogee (Persian / Venetian)", "Elegant S-curve reversing from convex to concave"),
            ("TUDOR", "Tudor (Four-Centered)", "Flattened, wide pointed arch with tight corner radiuses"),
            ("SEGMENTAL", "Segmental (Shallow)", "Robust, shallow slice of a massive circle"),
            ("TREFOIL", "Trefoil (Gothic Tracery)", "Three-lobed overlapping clover arch"),
            ("LANCET", "Lancet (Sharp Gothic)", "Extremely tall, sharp, and narrow pointed arch"),
            ("FLAT", "Flat (Jack Arch)", "Horizontal structural opening with slight camber"),
            ("MOON", "Moon Gate (Chinese)", "Continuous massive circular garden passageway"),
            ("CORBELLED", "Corbelled (Mayan/Early Indian)", "Jagged structural step pyramid arch")
        ],
        default="BENGALI",
        update=update_callback
    )

    # New Arch Customization Sliders
    arch_horseshoe_pinch: FloatProperty(name="Base Pinch Depth", default=0.25, min=0.0, max=0.6, update=update_callback)
    arch_ogee_inflection: FloatProperty(name="Curve Inflection Height", default=0.5, min=0.2, max=0.8, update=update_callback)
    arch_tudor_corner: FloatProperty(name="Corner Radius", default=0.2, min=0.05, max=0.5, update=update_callback)
    arch_trefoil_lobe_size: FloatProperty(name="Lobe Pinch Depth", default=0.4, min=0.1, max=0.8, update=update_callback)
    arch_lancet_sharpness: FloatProperty(name="Peak Sharpness", default=1.8, min=1.1, max=3.5, update=update_callback)
    arch_flat_camber: FloatProperty(name="Upward Camber", default=0.05, min=0.0, max=0.3, update=update_callback)
    arch_corbel_steps: IntProperty(name="Corbel Step Count", default=8, min=3, max=32, update=update_callback)

    width: FloatProperty(name="Span Width", default=3.0, min=0.5, max=50.0, update=update_callback)
    height: FloatProperty(name="Arch Rise Height", default=1.5, min=0.1, max=20.0, update=update_callback)
    depth: FloatProperty(name="Extrusion Depth", default=0.5, min=0.05, max=10.0, update=update_callback)
    thickness: FloatProperty(name="Radial Thickness", default=0.28, min=0.02, max=5.0, update=update_callback)
    frame_width: FloatProperty(name="Frame Pillar Width", default=0.25, min=0.05, max=2.0, update=update_callback)
    frame_beam_height: FloatProperty(name="Top Beam Height", default=0.35, min=0.05, max=3.0, update=update_callback)

    pillar_style: EnumProperty(
        name="Shaft Profile",
        items=[
            ("FLAT", "Square Block", "Clean un-ornamented four-sided structural pier columns"),
            ("ROUNDED", "Smooth Cylinder", "Continuous circular lathe column shafts"),
            ("FLUTED", "Classical Fluted", "Classical structural shafts detailed with parallel grooved channels"),
            ("REED", "Bundled Reed (Egyptian)", "Convex bulging vertical bands resembling tied papyrus stems"),
            ("TUSCAN", "Tuscan Entasis", "Smooth circular shaft with a subtle structural outward bulge"),
            ("SOLOMONIC", "Solomonic Twisted", "Baroque corkscrew spiraling twisted shaft"),
            ("HOYSALA", "Hoysala Lathe-Turned", "Deeply cut, high-frequency horizontal stone rings"),
            ("COMPOUND", "Gothic Compound Pier", "Central core orbited by tightly clustered smaller cylindrical shafts"),
            ("ALHAMBRA", "Alhambra Coupled", "Twin elegant, hyper-slender cylindrical shafts sharing a base"),
            ("DRAVIDIAN", "Dravidian Multi-Faceted", "Square base transitioning into an octagonal mid-section"),
            ("YALI", "Yali Bracket Base", "Structural square pillar featuring a massive forward-protruding beast bracket")
        ],
        default="FLAT",
        update=update_callback
    )

    stambha_width: FloatProperty(name="Shaft Width", default=0.42, min=0.05, max=5.0, update=update_callback)
    stambha_depth: FloatProperty(name="Shaft Depth", default=0.42, min=0.05, max=5.0, update=update_callback)
    stambha_height: FloatProperty(name="Shaft Height", default=2.4, min=0.5, max=100.0, update=update_callback)
    
    flute_count: IntProperty(name="Flute Rib Count", default=8, min=4, max=64, update=update_callback)
    flute_depth: FloatProperty(name="Flute Rib Depth", default=0.10, min=0.0, max=0.5, update=update_callback)

    pillar_solomonic_twists: FloatProperty(name="Spiral Revolutions", default=1.5, min=0.1, max=10.0, update=update_callback)
    pillar_entasis_bulge: FloatProperty(name="Entasis Bulge Ratio", default=0.15, min=0.0, max=1.0, update=update_callback)
    pillar_hoysala_rings: IntProperty(name="Lathe Ring Count", default=12, min=3, max=50, update=update_callback)

    trim_resolution: IntProperty(name="Circular Resolution", default=32, min=4, max=128, description="Set to 8 for Octagons, 32+ for Smooth circles", update=update_callback)
    base_step_count: IntProperty(name="Base Steps/Rings", default=3, min=1, max=10, update=update_callback)

    base_attic_plinth_ratio: FloatProperty(name="Plinth Height Ratio", default=0.3, min=0.1, max=0.8, update=update_callback)
    base_attic_torus_bulge: FloatProperty(name="Torus (Ring) Bulge", default=1.0, min=0.1, max=2.0, update=update_callback)
    base_attic_scotia_depth: FloatProperty(name="Scotia (Groove) Depth", default=0.8, min=0.0, max=2.0, update=update_callback)

    padma_petals: IntProperty(name="Lotus Petal Count", default=16, min=4, max=64, update=update_callback)
    padma_depth: FloatProperty(name="Petal Ridge Depth", default=0.15, min=0.0, max=1.0, update=update_callback)

    capital_ionic_volute_scale: FloatProperty(name="Volute Radius (Scale)", default=1.0, min=0.2, max=2.5, update=update_callback)
    capital_ionic_scroll_extension: FloatProperty(name="Volute Spread Width", default=1.0, min=0.5, max=2.5, update=update_callback)
    capital_ionic_cushion_bulge: FloatProperty(name="Echinus Bulge (Cushion)", default=1.0, min=0.5, max=2.0, update=update_callback)

    base_style: EnumProperty(
        name="Base Shape",
        items=[
            ("SQUARE", "Stepped Square", "Traditional box steps"),
            ("CIRCULAR", "Circular Rings", "Lathe turned circular steps"),
            ("PYRAMID", "Stepped Pyramid", "Tapering pyramid blocks"),
            ("ATTIC", "Attic (Classical Roman)", "Stacked convex rings and concave dips on a square plinth"),
            ("PADMA", "Padma (Indian Lotus)", "Flared circular rings mimicking layered lotus petals"),
            ("EGYPTIAN", "Egyptian Disc", "Massive low-profile flat circular stone drum base")
        ],
        default="SQUARE",
        update=update_callback
    )
    base_width: FloatProperty(name="Base Width", default=0.72, min=0.1, max=6.0, update=update_callback)
    base_depth: FloatProperty(name="Base Depth", default=0.72, min=0.1, max=6.0, update=update_callback)
    base_height: FloatProperty(name="Base Height", default=0.28, min=0.05, max=3.0, update=update_callback)
    
    capital_step_count: IntProperty(name="Capital Steps/Rings", default=3, min=1, max=10, update=update_callback)

    capital_style: EnumProperty(
        name="Capital Shape",
        items=[
            ("SQUARE", "Stepped Square", "Traditional box steps"),
            ("CIRCULAR", "Circular Rings", "Lathe turned circular steps"),
            ("PYRAMID", "Stepped Pyramid", "Tapering pyramid blocks"),
            ("AMALAKA", "Amalaka (Ribbed Cushion)", "Flattened melon-like ribbed disk profile from Indian temple architecture"),
            ("PADMA", "Padma (Indian Lotus)", "Upright flared circular rings mimicking layered lotus petals"),
            ("IONIC", "Ionic Volute Cushion", "Classical Western scrolling side-bracket cushion"),
            ("DOUGONG", "Dougong (Asian Bracket)", "Interlocking tiered structural timber block system")
        ],
        default="SQUARE",
        update=update_callback
    )

    capital_width: FloatProperty(name="Capital Width", default=0.78, min=0.05, max=6.0, update=update_callback)
    capital_height: FloatProperty(name="Capital Height", default=0.32, min=0.05, max=3.0, update=update_callback)
    capital_depth: FloatProperty(name="Capital Depth", default=0.85, min=0.1, max=6.0, update=update_callback)

    mughal_window_style: EnumProperty(
        name="Window Layout",
        items=[
            ("TRADITIONAL", "Traditional Dalan", ""),
            ("NAUBAT_KHANA", "Naubat Khana Gate", ""),
            ("THAKUR_DALAN", "Thakur Dalan Sanctuary", ""),
            ("INDO_SARACENIC", "Indo-Saracenic Arcade", "")
        ],
        default="TRADITIONAL",
        update=update_callback
    )

    mughal_cusps_count: IntProperty(name="Cusp Count (Lobes)", default=4, min=1, max=16, update=update_callback)
    mughal_cusp_depth: FloatProperty(name="Cusp Indent Depth", default=0.12, min=0.0, max=0.5, update=update_callback)
    mughal_cusp_sharpness: FloatProperty(name="Cusp Sharpness Peak", default=1.2, min=0.2, max=4.0, update=update_callback)
    mughal_shoulder_height: FloatProperty(name="Shoulder Rise Boundary", default=0.35, min=0.0, max=1.0, update=update_callback)
    mughal_center_crown_width: FloatProperty(name="Crown Peak Width", default=0.20, min=0.05, max=0.5, update=update_callback)
    mughal_center_crown_height: FloatProperty(name="Crown Peak Height", default=0.15, min=0.0, max=0.5, update=update_callback)

    enable_support_beam: BoolProperty(
        name="Top Support Beam",
        description="Connect pillars with a top horizontal beam. Disable for disjointed gates",
        default=True,
        update=update_callback
    )

    enable_spring_block: BoolProperty(name="Enable Springer Trim", default=True, update=update_callback)
    spring_block_width: FloatProperty(name="Springer Extension", default=0.18, min=0.01, max=2.0, update=update_callback)
    spring_block_height: FloatProperty(name="Springer Depth", default=0.22, min=0.01, max=2.0, update=update_callback)
    
    enable_arch_root: BoolProperty(name="Enable Structural Root", default=True, update=update_callback)
    arch_root_width: FloatProperty(name="Root Extent", default=0.22, min=0.01, max=2.0, update=update_callback)
    arch_root_height: FloatProperty(name="Root Projection", default=0.16, min=0.01, max=2.0, update=update_callback)

    arch_count: IntProperty(name="Bay Iteration Count", default=3, min=2, max=32, update=update_callback)
    gap_between_arches: FloatProperty(name="Inter-Bay Pier Clearance", default=0.0, min=0.0, max=10.0, update=update_callback)
    
    multi_stambha_mode: EnumProperty(
        name="Column Sharing Type",
        items=[
            ("SHARED", "Shared Monolithic Pillar", ""),
            ("SEPARATE", "Independent Double Pillars", "")
        ],
        default="SHARED",
        update=update_callback
    )

    arch_segments: IntProperty(name="Curve Subdivision Steps", default=32, min=8, max=256, update=update_callback)