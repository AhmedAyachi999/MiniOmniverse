# Omniverse JT Shelf Builder

Builds a USD shelf scene from an exported JT mesh JSON file.

The project does not read `.jt` files directly. It reads an `*_omniverse_meshes.txt` export with format `omniverse_mesh_export_v1`, references a shelf environment `.usda` file, places meshes into shelf slots, and writes a new `.usda` stage.

## Requirements

- Python 3.11+
- `numpy`
- `usd-core`

## Setup

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install numpy usd-core
```

## Usage

Pass the shelf environment stage and one mesh export:

```powershell
python main.py --env-stage "path\to\shelf.usda" --mesh-export "path\to\model_omniverse_meshes.txt" --output-stage "_assets\model_on_shelf.usda"
```

Or pass a directory and the newest `*_omniverse_meshes.txt` file will be used:

```powershell
python main.py --env-stage "path\to\shelf.usda" --export-dir "path\to\exports" --output-stage "_assets\latest_meshes_on_shelf.usda"
```

If `--output-stage` is omitted, the default output is:

```text
_assets/jt_meshes_on_shelf.usda
```

Open the result with:

```powershell
usdview "_assets\jt_meshes_on_shelf.usda"
```

## Input Format

```json
{
  "format": "omniverse_mesh_export_v1",
  "source_jt": "path/to/source.jt",
  "meshes": [
    {
      "name": "shape_0",
      "points": [[0, 0, 0], [1, 0, 0], [0, 1, 0]],
      "triangleVertexIndices": [[0, 1, 2]]
    }
  ]
}
```
