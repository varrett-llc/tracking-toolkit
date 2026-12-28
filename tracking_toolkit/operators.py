import bpy

from .provider_openxr import XRProvider
from .tracking import (
    start_recording,
    stop_recording,
    append_buffer,
    update_tracker_list,
    apply_poses,
    clear_buffer,
)
from .utils import (
    check_refs,
    create_bone_references,
    create_empty_references,
    log,
    get_state,
    get_context,
    get_providers,
)

xr_provider: XRProvider = None


class ToggleRecordOperator(bpy.types.Operator):
    bl_idname = "id.toggle_recording"
    bl_label = "Toggle tracker recording"

    def execute(self, context):
        track_state = get_state()

        # Double check state, though this should have been checked before
        if not (xr_provider and xr_provider.is_running):
            return {"FINISHED"}

        if track_state.recording:
            stop_recording()
        else:
            if len(get_context().trackers) == 0:
                self.report({"ERROR"}, "No trackers exist to record.")
                return {"CANCELLED"}

            if not check_refs():
                if get_context().use_bones:
                    create_bone_references()
                else:
                    create_empty_references()

            start_recording()

        return {"FINISHED"}


class ToggleActiveOperator(bpy.types.Operator):
    bl_idname = "id.toggle_active"
    bl_label = "Toggle the OpenXR tracking state"

    def execute(self, context):
        global xr_provider
        track_state = get_state()

        if xr_provider and xr_provider.is_running:
            log("Stopping XR.")

            # __del__ deregisters the provider.
            xr_provider.disable()
            xr_provider = None

            track_state.modal_running = False
        else:
            log("Starting XR.")

            # __init__ registers the provider.
            xr_provider = XRProvider()
            xr_provider.enable()

            track_state.modal_running = True
            bpy.ops.id.tracking_preview_modal("INVOKE_DEFAULT")
        return {"FINISHED"}


class CreateRefsOperator(bpy.types.Operator):
    bl_idname = "id.add_tracker_res"
    bl_label = "Create tracker target references"
    bl_options = {"UNDO"}

    @staticmethod
    def execute(self, context):
        # Create references.
        if get_context().use_bones:
            create_bone_references()
        else:
            create_empty_references()

        return {"FINISHED"}


class TrackingPreviewModalOperator(bpy.types.Operator):
    bl_idname = "id.tracking_preview_modal"
    bl_label = "Tracking Realtime Preview"

    _timer = None

    def _start_preview(self, context):
        clear_buffer()

        # Create an event timer to keep the modal running.
        self._timer = context.window_manager.event_timer_add(
            1.0 / 90.0, window=context.window
        )

        log("Realtime preview started.")

    def _stop_preview(self, context):
        clear_buffer()
        get_state().recording = False

        log("Realtime preview stopped.")

        if self._timer:
            context.window_manager.event_timer_remove(self._timer)
            self._timer = None

    def invoke(self, context, event):
        self._start_preview(context)
        context.window_manager.modal_handler_add(self)
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        track_state = get_state()

        if not track_state.modal_running:
            self._stop_preview(context)
            return {"CANCELLED"}

        if event.type == "TIMER":
            for name, provider in get_providers().items():
                poses = provider.poll()
                if poses:
                    update_tracker_list(poses)
                    apply_poses(poses)
                    append_buffer(poses)

            return {"RUNNING_MODAL"}

        return {"PASS_THROUGH"}
