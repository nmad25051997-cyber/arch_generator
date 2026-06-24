import bpy
from bpy.types import Panel

class VIEW3D_PT_arch_generator(Panel):
    bl_label = "Arch Generator"
    bl_idname = "VIEW3D_PT_arch_generator"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Arch"

    def draw(self, context):
        layout = self.layout
        
        try:
            row = layout.row()
            row.scale_y = 1.8
            row.operator("mesh.arch_create", text="Generate New Arch", icon="ADD")
            
            obj = context.active_object
            is_mansion = obj and getattr(obj, "type", "") == "MESH" and "arch_mansion_generator_object" in obj

            if not is_mansion:
                layout.separator()
                box = layout.box()
                box.label(text="Select an Arch to edit its settings.", icon="INFO")
                return

            if not hasattr(obj, "arch_props"):
                layout.separator()
                layout.label(text="Object data mismatch. Please generate a new one.", icon="ERROR")
                return
                
            props = obj.arch_props

            # System Configuration
            box = layout.box()
            box.label(text="System Configuration", icon="TOOL_SETTINGS")
            box.prop(props, "mode")
            box.prop(props, "frame_type")
            
            box.separator()
            box.prop(props, "arch_style")
            
            # Dynamic Arch Profile Customizations
            if props.arch_style in {"HORSESHOE", "OGEE", "TUDOR", "TREFOIL", "LANCET", "FLAT", "CORBELLED", "MUGHAL"}:
                abox = box.box()
                abox.label(text="Arch Profile Customizations", icon="MOD_CURVE")
                if props.arch_style == "HORSESHOE":
                    abox.prop(props, "arch_horseshoe_pinch")
                elif props.arch_style == "OGEE":
                    abox.prop(props, "arch_ogee_inflection")
                elif props.arch_style == "TUDOR":
                    abox.prop(props, "arch_tudor_corner")
                elif props.arch_style == "TREFOIL":
                    abox.prop(props, "arch_trefoil_lobe_size")
                elif props.arch_style == "LANCET":
                    abox.prop(props, "arch_lancet_sharpness")
                elif props.arch_style == "FLAT":
                    abox.prop(props, "arch_flat_camber")
                elif props.arch_style == "CORBELLED":
                    abox.prop(props, "arch_corbel_steps")
                elif props.arch_style == "MUGHAL":
                    abox.prop(props, "mughal_window_style")
                    abox.prop(props, "mughal_cusps_count")
                    abox.prop(props, "mughal_cusp_depth")
                    abox.prop(props, "mughal_cusp_sharpness")
                    abox.prop(props, "mughal_shoulder_height")

            # Global Dimensions
            box = layout.box()
            box.label(text="Global Dimensions", icon="EMPTY_AXIS")
            grid = box.grid_flow(columns=2, align=True)
            grid.prop(props, "width")
            grid.prop(props, "height")
            grid.prop(props, "depth")
            grid.prop(props, "thickness", text="Arch Thickness")

            if props.frame_type == "FRAME_ONLY":
                box = layout.box()
                box.label(text="Frame Component Controls", icon="MOD_SOLIDIFY")
                box.prop(props, "frame_width")
                box.prop(props, "frame_beam_height")

            if props.frame_type == "FULL":
                box = layout.box()
                box.label(text="Pillar Configuration", icon="MESH_CYLINDER")
                box.prop(props, "pillar_style")
                
                if props.pillar_style in {"FLUTED", "REED", "SOLOMONIC"}:
                    box.prop(props, "flute_count")
                    box.prop(props, "flute_depth")
                if props.pillar_style == "SOLOMONIC":
                    box.prop(props, "pillar_solomonic_twists")
                if props.pillar_style == "TUSCAN":
                    box.prop(props, "pillar_entasis_bulge")
                if props.pillar_style == "HOYSALA":
                    box.prop(props, "pillar_hoysala_rings")
                
                box.prop(props, "stambha_width")
                box.prop(props, "stambha_depth")
                box.prop(props, "stambha_height")

                col = box.column(align=True)
                col.label(text="Base Trim Dimensions:")
                col.prop(props, "base_style")
                
                if props.base_style in {"SQUARE", "CIRCULAR", "PYRAMID"}:
                    col.prop(props, "base_step_count")
                if props.base_style in {"CIRCULAR", "ATTIC", "EGYPTIAN", "PADMA"}:
                    col.prop(props, "trim_resolution")
                if props.base_style == "ATTIC":
                    col.prop(props, "base_attic_plinth_ratio")
                    col.prop(props, "base_attic_torus_bulge")
                    col.prop(props, "base_attic_scotia_depth")
                if props.base_style == "PADMA":
                    col.prop(props, "padma_petals")
                    col.prop(props, "padma_depth")
                    
                col.prop(props, "base_width")
                col.prop(props, "base_depth")
                col.prop(props, "base_height")
                
                col.separator()
                col.label(text="Capital Trim Dimensions:")
                col.prop(props, "capital_style")
                
                if props.capital_style in {"SQUARE", "CIRCULAR", "PYRAMID"}:
                    col.prop(props, "capital_step_count")
                if props.capital_style in {"CIRCULAR", "IONIC", "AMALAKA", "DOUGONG", "PADMA"}:
                    col.prop(props, "trim_resolution")
                if props.capital_style == "PADMA":
                    col.prop(props, "padma_petals")
                    col.prop(props, "padma_depth")
                if props.capital_style == "IONIC":
                    col.prop(props, "capital_ionic_volute_scale")
                    col.prop(props, "capital_ionic_scroll_extension")
                    col.prop(props, "capital_ionic_cushion_bulge")
                    
                col.prop(props, "capital_width")
                col.prop(props, "capital_height")
                col.prop(props, "capital_depth")

            box = layout.box()
            box.label(text="Structural Anchors", icon="MOD_BUILD")
            box.prop(props, "enable_support_beam", text="Connect Top Beam (Join Pillars)")
            box.separator()
            
            row = box.row()
            row.prop(props, "enable_spring_block")
            if props.enable_spring_block:
                col = box.column(align=True)
                col.prop(props, "spring_block_width")
                col.prop(props, "spring_block_height")
                
            box.separator()
            row = box.row()
            row.prop(props, "enable_arch_root")
            if props.enable_arch_root:
                col = box.column(align=True)
                col.prop(props, "arch_root_width")
                col.prop(props, "arch_root_height")

            if props.mode == "MULTI":
                box = layout.box()
                box.label(text="Multi Arch Array System", icon="MOD_ARRAY")
                box.prop(props, "arch_count")
                box.prop(props, "gap_between_arches")
                box.prop(props, "multi_stambha_mode")

            box = layout.box()
            box.label(text="Topology Resolution", icon="PREFERENCES")
            box.prop(props, "arch_segments")
            
        except Exception as e:
            layout.separator()
            box = layout.box()
            box.label(text="UI Error Encountered:", icon="ERROR")
            box.label(text=str(e))