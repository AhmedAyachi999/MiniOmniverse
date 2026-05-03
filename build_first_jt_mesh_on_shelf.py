import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from pxr import Gf, Usd, UsdGeom


OUTPUT_STAGE_PATH = Path("_assets/jt_meshes_on_shelf.usda")
SOURCE_SHELF_PATH = "/World/Shelf"
REFERENCED_SHELF_PATH = "/World/Shelf"
JT_OBJECT_GROUP_PATH = f"{REFERENCED_SHELF_PATH}/JTImportedObject"
SOURCE_SHELF_OBJECT_PATHS = [
    f"{REFERENCED_SHELF_PATH}/ObjectA",
    f"{REFERENCED_SHELF_PATH}/ObjectB",
    f"{REFERENCED_SHELF_PATH}/ObjectC",
]

SHELF_SLOT_CENTERS = [
    Gf.Vec3d(-8.0, 1.07, -1.40),
    Gf.Vec3d(-8.0, 1.07, -1.00),
    Gf.Vec3d(-8.0, 1.07, -0.60),
    Gf.Vec3d(-8.0, 1.07, -0.20),
    Gf.Vec3d(-8.0, 1.07, 0.20),
    Gf.Vec3d(-8.0, 1.07, 0.60),
    Gf.Vec3d(-8.0, 1.07, 1.00),
    Gf.Vec3d(-8.0, 1.07, 1.40),
    Gf.Vec3d(-8.0, 3.07, -1.40),
    Gf.Vec3d(-8.0, 3.07, -1.00),
    Gf.Vec3d(-8.0, 3.07, -0.60),
    Gf.Vec3d(-8.0, 3.07, -0.20),
    Gf.Vec3d(-8.0, 3.07, 0.20),
    Gf.Vec3d(-8.0, 3.07, 0.60),
    Gf.Vec3d(-8.0, 3.07, 1.00),
    Gf.Vec3d(-8.0, 3.07, 1.40),
    Gf.Vec3d(-8.0, 5.07, -1.40),
    Gf.Vec3d(-8.0, 5.07, -1.00),
    Gf.Vec3d(-8.0, 5.07, -0.60),
    Gf.Vec3d(-8.0, 5.07, -0.20),
    Gf.Vec3d(-8.0, 5.07, 0.20),
    Gf.Vec3d(-8.0, 5.07, 0.60),
    Gf.Vec3d(-8.0, 5.07, 1.00),
    Gf.Vec3d(-8.0, 5.07, 1.40),
]
MAX_SLOT_DEPTH = 0.46
MAX_SLOT_HEIGHT = 0.58
MAX_SLOT_WIDTH = 0.28
SHELF_FRONT_ROTATE_Y = -90.0
FRONT_CAMERA_PATH = "/World/FrontCamera"
FRONT_CAMERA_TRANSLATE = Gf.Vec3d(0.0, 4.15, 8.0)
FRONT_CAMERA_ROTATE = Gf.Vec3f(-4.0, 0.0, 0.0)
MESH_COLORS = [
    Gf.Vec3f(0.72, 0.72, 0.78),
    Gf.Vec3f(0.76, 0.61, 0.44),
    Gf.Vec3f(0.45, 0.64, 0.78),
    Gf.Vec3f(0.67, 0.74, 0.49),
    Gf.Vec3f(0.78, 0.53, 0.53),
    Gf.Vec3f(0.58, 0.56, 0.76),
    Gf.Vec3f(0.73, 0.68, 0.42),
    Gf.Vec3f(0.47, 0.70, 0.66),
]
SUPPORTED_EXPORT_FORMAT = "omniverse_mesh_export_v1"


@dataclass
class DecodedShelfMesh:
    name: str
    points: np.ndarray
    triangles: np.ndarray


def _latest_mesh_export_path(export_dir: Path) -> Path:
    export_candidates = sorted(
        export_dir.glob("*_omniverse_meshes.txt"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    if not export_candidates:
        raise RuntimeError(
            f"No mesh export files found in {export_dir}\n"
            f"Run the JT project exporter first."
        )
    return export_candidates[0]


def _load_export_payload(export_path: Path) -> dict:
    if not export_path.exists():
        raise RuntimeError(
            f"Mesh export file not found: {export_path}\n"
            f"Run the JT project exporter first."
        )

    try:
        return json.loads(export_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid mesh export JSON in {export_path}: {exc}") from exc


def _triangles_from_mesh_entry(mesh_entry: dict) -> np.ndarray:
    triangles = np.asarray(mesh_entry.get("triangleVertexIndices"), dtype=np.int32)
    if triangles.ndim != 2 or triangles.shape[1] != 3:
        raise RuntimeError(
            f"Mesh {mesh_entry.get('name', '<unnamed>')} has invalid triangleVertexIndices data"
        )
    return triangles


def _load_exported_meshes(export_path: Path) -> list[DecodedShelfMesh]:
    payload = _load_export_payload(export_path)
    export_format = payload.get("format")
    if export_format != SUPPORTED_EXPORT_FORMAT:
        raise RuntimeError(
            f"Unsupported mesh export format {export_format!r} in {export_path}"
        )

    mesh_entries = payload.get("meshes")
    if not isinstance(mesh_entries, list) or not mesh_entries:
        raise RuntimeError(f"No meshes found in {export_path}")

    decoded_meshes: list[DecodedShelfMesh] = []
    for mesh_entry in mesh_entries:
        name = mesh_entry.get("name")
        points_data = mesh_entry.get("points")
        if not isinstance(name, str) or points_data is None:
            raise RuntimeError(f"Invalid mesh entry in {export_path}")

        points = np.asarray(points_data, dtype=np.float64)
        if points.ndim != 2 or points.shape[1] != 3:
            raise RuntimeError(f"Mesh {name} has invalid point data")

        triangles = _triangles_from_mesh_entry(mesh_entry)
        decoded_meshes.append(
            DecodedShelfMesh(name=name, points=points, triangles=triangles)
        )

    return decoded_meshes


def _fit_points_to_slot(points: np.ndarray) -> np.ndarray:
    mins = points.min(axis=0)
    maxs = points.max(axis=0)
    size = maxs - mins
    if np.all(size <= 1e-9):
        raise RuntimeError(f"Degenerate mesh size: {size.tolist()}")

    scale_candidates = []
    if size[0] > 1e-9:
        scale_candidates.append(MAX_SLOT_DEPTH / size[0])
    if size[1] > 1e-9:
        scale_candidates.append(MAX_SLOT_HEIGHT / size[1])
    if size[2] > 1e-9:
        scale_candidates.append(MAX_SLOT_WIDTH / size[2])
    scale = min(scale_candidates)

    center_x = (mins[0] + maxs[0]) / 2.0
    center_z = (mins[2] + maxs[2]) / 2.0
    anchor = np.array([center_x, mins[1], center_z], dtype=np.float64)
    return (points - anchor) * scale


def _extent_from_points(points: np.ndarray) -> list[Gf.Vec3f]:
    mins = points.min(axis=0)
    maxs = points.max(axis=0)
    return [Gf.Vec3f(*mins.tolist()), Gf.Vec3f(*maxs.tolist())]


def _author_stage_timing(stage: Usd.Stage, source_stage: Usd.Stage) -> None:
    stage.SetStartTimeCode(source_stage.GetStartTimeCode())
    stage.SetEndTimeCode(source_stage.GetEndTimeCode())
    time_codes_per_second = source_stage.GetTimeCodesPerSecond()
    if time_codes_per_second and time_codes_per_second > 0:
        stage.SetTimeCodesPerSecond(time_codes_per_second)


def _hide_source_shelf_objects(stage: Usd.Stage) -> None:
    for prim_path in SOURCE_SHELF_OBJECT_PATHS:
        prim = stage.OverridePrim(prim_path)
        UsdGeom.Imageable(prim).GetVisibilityAttr().Set(UsdGeom.Tokens.invisible)


def _author_front_camera(stage: Usd.Stage) -> None:
    camera = UsdGeom.Camera.Define(stage, FRONT_CAMERA_PATH)
    xform_api = UsdGeom.XformCommonAPI(camera.GetPrim())
    xform_api.SetTranslate(FRONT_CAMERA_TRANSLATE)
    xform_api.SetRotate(FRONT_CAMERA_ROTATE, UsdGeom.XformCommonAPI.RotationOrderXYZ)


def _author_mesh(
    stage: Usd.Stage,
    mesh_payload: DecodedShelfMesh,
    slot_center: Gf.Vec3d,
    color: Gf.Vec3f,
) -> None:
    local_points = _fit_points_to_slot(mesh_payload.points)
    mesh_xform = UsdGeom.Xform.Define(stage, f"{JT_OBJECT_GROUP_PATH}/{mesh_payload.name}")
    UsdGeom.XformCommonAPI(mesh_xform).SetTranslate(slot_center)

    mesh = UsdGeom.Mesh.Define(stage, f"{JT_OBJECT_GROUP_PATH}/{mesh_payload.name}/Mesh")
    mesh.CreateSubdivisionSchemeAttr().Set(UsdGeom.Tokens.none)
    mesh.CreatePointsAttr([Gf.Vec3f(*point.tolist()) for point in local_points])
    mesh.CreateFaceVertexCountsAttr([3] * len(mesh_payload.triangles))
    mesh.CreateFaceVertexIndicesAttr(mesh_payload.triangles.reshape(-1).tolist())
    mesh.CreateExtentAttr(_extent_from_points(local_points))
    mesh.CreateDisplayColorAttr([color])
    mesh.CreateDoubleSidedAttr(True)


def build_stage(
    env_stage_path: Path,
    mesh_export_path: Path | None = None,
    output_stage_path: Path | None = None,
    export_dir: Path | None = None,
):
    if mesh_export_path is None:
        if export_dir is None:
            raise RuntimeError("Pass --mesh-export or --export-dir.")
        mesh_export_path = _latest_mesh_export_path(export_dir)
    output_stage_path = output_stage_path or OUTPUT_STAGE_PATH

    decoded_meshes = _load_exported_meshes(mesh_export_path)
    if len(decoded_meshes) > len(SHELF_SLOT_CENTERS):
        raise RuntimeError(
            f"Not enough shelf slots for {len(decoded_meshes)} meshes; "
            f"configured slots: {len(SHELF_SLOT_CENTERS)}"
        )

    env_stage = Usd.Stage.Open(str(env_stage_path))
    if env_stage is None:
        raise RuntimeError(f"Could not open shelf stage: {env_stage_path}")

    output_stage_path.parent.mkdir(parents=True, exist_ok=True)
    if output_stage_path.exists():
        output_stage_path.unlink()
    stage = Usd.Stage.CreateNew(str(output_stage_path))
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
    _author_stage_timing(stage, env_stage)

    world = UsdGeom.Xform.Define(stage, "/World")
    stage.SetDefaultPrim(world.GetPrim())

    shelf = stage.DefinePrim(REFERENCED_SHELF_PATH, "Xform")
    shelf.GetReferences().AddReference(str(env_stage_path), SOURCE_SHELF_PATH)
    UsdGeom.XformCommonAPI(shelf).SetRotate(
        Gf.Vec3f(0.0, SHELF_FRONT_ROTATE_Y, 0.0),
        UsdGeom.XformCommonAPI.RotationOrderXYZ,
    )
    _hide_source_shelf_objects(stage)
    UsdGeom.Xform.Define(stage, JT_OBJECT_GROUP_PATH)
    _author_front_camera(stage)

    for index, mesh_payload in enumerate(decoded_meshes):
        slot_center = SHELF_SLOT_CENTERS[index]
        color = MESH_COLORS[index % len(MESH_COLORS)]
        _author_mesh(stage, mesh_payload, slot_center, color)

    stage.GetRootLayer().Save()
    print(f"Saved: {output_stage_path}")


if __name__ == "__main__":
    raise SystemExit("Run this through main.py and pass --env-stage.")
