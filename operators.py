import bpy
from bpy.types import Operator
from .builders import rebuild_mesh

ADDON_OBJECT_MARKER = "arch_mansion_generator_object"

class ARCH_OT_create(Operator):
    """Generates a brand new independent procedural arch at the 3D cursor."""
    bl_idname = "mesh.arch_create"
    bl_label = "Generate New Arch"
    bl_description = "Creates a new completely independent arch asset instance at the 3D Cursor"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        # ALWAYS force-create a brand new object to allow stacking multiple assets
        mesh = bpy.data.meshes.new("Arch_Mansion_Mesh")
        new_obj = bpy.data.objects.new("Arch Mansion", mesh)
        context.collection.objects.link(new_obj)
        
        # Tag it uniquely so our UI scripts can distinguish it from generic meshes
        new_obj[ADDON_OBJECT_MARKER] = True
        
        # Center its transformation matrices to the current viewport cursor 
        new_obj.location = context.scene.cursor.location

        # Un-link previous selection structures and lock into the new mesh instance
        bpy.ops.object.select_all(action="DESELECT")
        new_obj.select_set(True)
        context.view_layer.objects.active = new_obj

        # Execute structural compilation for initial geometry output
        rebuild_mesh(context, new_obj)
        return {"FINISHED"}