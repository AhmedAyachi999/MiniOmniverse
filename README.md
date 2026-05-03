# Omniverse JT Shelf Builder

Builds a USD shelf scene from a JT mesh export.

The script does not read `.jt` files directly. It expects an exported `*_omniverse_meshes.txt` JSON file with format `omniverse_mesh_export_v1`, places the meshes into shelf slots, references a shelf environment USDA file, and writes a `.usda` stage.

## Files

- `main.py`: command-line entry point
- `build_first_jt_mesh_on_shelf.py`: USD scene builder
- `_assets/jt_meshes_on_shelf.usda`: default generated output

## Requirements

- Windows / PowerShell
- Python 3.11+
- `numpy`
- `usd-core`

## Setup

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install numpy usd-core
```

Set the shelf environment path in `build_first_jt_mesh_on_shelf.py` before running:

```python
ENV_STAGE_PATH = Path(r"C:\Users\Ahmed\Downloads\worker_shelf_table1.usda")
```

## Usage

Use one explicit mesh export:

```powershell
python main.py --mesh-export "C:\path\to\CoffeeMaker_omniverse_meshes.txt" --output-stage "_assets\coffee_on_shelf.usda"
```

Or use the newest `*_omniverse_meshes.txt` from a folder:

```powershell
python main.py --export-dir "C:\path\to\exports" --output-stage "_assets\latest_meshes_on_shelf.usda"
```

Open the result:

```powershell
usdview "_assets\jt_meshes_on_shelf.usda"
```

## Input Format

```json
{
  "format": "omniverse_mesh_export_v1",
  "source_jt": "C:\\path\\to\\source.jt",
  "meshes": [
    {
      "name": "shape_0",
      "points": [[0, 0, 0], [1, 0, 0], [0, 1, 0]],
      "triangleVertexIndices": [[0, 1, 2]]
    }
  ]
}
```
