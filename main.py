import argparse
from pathlib import Path

from build_first_jt_mesh_on_shelf import build_stage


def main():
    parser = argparse.ArgumentParser(description="Build the shelf scene from a JT mesh export")
    parser.add_argument(
        "--env-stage",
        type=Path,
        required=True,
        help="Path to the shelf environment USDA file to reference",
    )
    parser.add_argument(
        "--mesh-export",
        type=Path,
        help="Explicit path to the exported mesh txt file from the JT project",
    )
    parser.add_argument(
        "--export-dir",
        type=Path,
        help="Directory to scan for the most recent *_omniverse_meshes.txt when --mesh-export is omitted",
    )
    parser.add_argument(
        "--output-stage",
        type=Path,
        help="Optional output USDA path",
    )
    args = parser.parse_args()

    build_stage(
        env_stage_path=args.env_stage.resolve(),
        mesh_export_path=args.mesh_export.resolve() if args.mesh_export else None,
        output_stage_path=args.output_stage.resolve() if args.output_stage else None,
        export_dir=args.export_dir.resolve() if args.export_dir else None,
    )


if __name__ == "__main__":
    main()
