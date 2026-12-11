"""Subpacote de visão computacional opcional e local para o VoltFlow."""

from voltflow.vision.camera_flow import (
    CameraSample,
    classify_camera_state,
    is_opencv_available,
    run_opencv_camera_probe,
    summarize_camera_samples,
)

__all__ = [
    "CameraSample",
    "classify_camera_state",
    "is_opencv_available",
    "run_opencv_camera_probe",
    "summarize_camera_samples",
]
