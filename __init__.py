_needs_reload = "bpy" in locals()

import bpy

from .tracking_toolkit import (
    operators,
    preferences,
    properties,
    ui,
    utils,
    tracking,
    provider,
    provider_openxr,
)

if _needs_reload:
    import importlib

    utils = importlib.reload(utils)
    provider = importlib.reload(provider)
    provider_xr = importlib.reload(provider_openxr)
    properties = importlib.reload(properties)
    preferences = importlib.reload(preferences)
    ui = importlib.reload(ui)
    tracking = importlib.reload(tracking)
    operators = importlib.reload(operators)

    print("Tracking Toolkit Reloaded")


@bpy.app.handlers.persistent
def scene_update_callback(scene, _):
    """
    When a tracker object is selected in the scene, make it active in the list too.
    This does not work with bones.
    """
    track_context = tracking.get_context()
    if track_context.use_bones:
        return

    selected = [obj for obj in scene.objects if obj.select_get()]
    if not selected:
        return

    active = selected[-1]
    for tracker in track_context.trackers:
        if tracker.naming.role_string == active.get("role_string"):
            if track_context.selected_tracker != tracker.index:
                track_context["selected_tracker"] = tracker.index


def register():
    print("Loading Tracking Toolkit...")

    # Props
    bpy.utils.register_class(properties.TrackingState)
    bpy.utils.register_class(properties.TrackerNaming)
    bpy.utils.register_class(properties.Tracker)
    bpy.utils.register_class(properties.TrackingContext)

    # Prefs
    bpy.utils.register_class(preferences.PreferenceNaming)
    bpy.utils.register_class(preferences.PreferenceInputMapping)
    bpy.utils.register_class(preferences.ResetNicknamesOperator)
    bpy.utils.register_class(preferences.Preferences)
    preferences.initialize_preferences()

    # Operators
    bpy.utils.register_class(operators.TrackingPreviewModalOperator)
    bpy.utils.register_class(operators.ToggleActiveOperator)
    bpy.utils.register_class(operators.CreateRefsOperator)
    bpy.utils.register_class(operators.ToggleRecordOperator)

    # Contexts
    bpy.types.WindowManager.TrackProviders = dict()
    bpy.types.WindowManager.TrackState = bpy.props.PointerProperty(
        type=properties.TrackingState
    )
    bpy.types.Scene.TrackContext = bpy.props.PointerProperty(
        type=properties.TrackingContext
    )

    # UI
    bpy.utils.register_class(ui.PANEL_UL_TrackerList)
    bpy.utils.register_class(ui.RecorderPanel)
    bpy.utils.register_class(ui.SessionSettingsPanel)

    # Handlers
    if scene_update_callback not in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.append(scene_update_callback)

    print("Loaded Tracking Toolkit")


def unregister():
    print("Unloading Tracking Toolkit...")

    # UI
    bpy.utils.unregister_class(ui.SessionSettingsPanel)
    bpy.utils.unregister_class(ui.RecorderPanel)
    bpy.utils.unregister_class(ui.PANEL_UL_TrackerList)

    # Contexts
    del bpy.types.Scene.TrackContext
    del bpy.types.WindowManager.TrackState
    del bpy.types.WindowManager.TrackProviders

    # Classes
    bpy.utils.unregister_class(operators.ToggleRecordOperator)
    bpy.utils.unregister_class(operators.CreateRefsOperator)
    bpy.utils.unregister_class(operators.ToggleActiveOperator)
    bpy.utils.unregister_class(operators.TrackingPreviewModalOperator)

    # Prefs
    bpy.utils.unregister_class(preferences.Preferences)
    bpy.utils.unregister_class(preferences.ResetNicknamesOperator)
    bpy.utils.unregister_class(preferences.PreferenceInputMapping)
    bpy.utils.unregister_class(preferences.PreferenceNaming)

    # Props
    bpy.utils.unregister_class(properties.TrackingContext)
    bpy.utils.unregister_class(properties.Tracker)
    bpy.utils.unregister_class(properties.TrackerNaming)
    bpy.utils.unregister_class(properties.TrackingState)

    # Handlers
    if scene_update_callback in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.remove(scene_update_callback)

    print("Unloaded Tracking Toolkit")


if __name__ == "__main__":
    register()
