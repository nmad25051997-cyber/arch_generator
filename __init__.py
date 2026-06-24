bl_info = {
    "name": "Arch generator",
    "author": "Aniruddhya Goswami",
    "version": (1, 0, 0),
    "blender": (5, 0, 0),
    "location": "View3D > Sidebar > arch builder",
    "description": "Procedural arch generator",
    "category": "Add Mesh"
}

import bpy
from bpy.props import PointerProperty

from .properties import ArchProperties
from .operators import ARCH_OT_create
from .ui import VIEW3D_PT_arch_generator

classes = (
    ArchProperties,
    ARCH_OT_create,
    VIEW3D_PT_arch_generator
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    # Attaches the property memory directly onto each object independently
    bpy.types.Object.arch_props = PointerProperty(type=ArchProperties)

def unregister():
    if hasattr(bpy.types.Object, "arch_props"):
        del bpy.types.Object.arch_props
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()