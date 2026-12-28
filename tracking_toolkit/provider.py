import bpy
from dataclasses import dataclass

import mathutils


@dataclass
class PoseData:
    pose: mathutils.Matrix


def get_providers() -> dict[str, "BaseProvider"]:
    """
    Get reference to tracking data providers.
    """
    return bpy.context.window_manager.TrackProviders or dict()


class BaseProvider:
    """
    Base class for TTK data providers
    """

    label: str
    id: str

    def __init__(self):
        providers = get_providers()

        name = self.__class__.__name__
        if name not in providers:
            bpy.context.window_manager.TrackProviders[name] = self

    def __del__(self):
        providers = get_providers()

        name = self.__class__.__name__
        if name in providers:
            del providers[name]

    @property
    def is_running(self) -> bool:
        raise NotImplementedError

    def enable(self):
        raise NotImplementedError

    def disable(self):
        raise NotImplementedError

    def active_trackers(self) -> list[str]:
        raise NotImplementedError

    def poll(self) -> dict[str, PoseData]:
        raise NotImplementedError
