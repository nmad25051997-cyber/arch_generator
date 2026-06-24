def clamp(value, minimum, maximum):
    """Standard boundary clamping algorithm to safely lock parametric scales."""
    return max(minimum, min(value, maximum))