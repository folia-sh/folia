"""Scaffold a new folia workspace."""

from pathlib import Path

import click
import yaml


TEMPLATE = {
    "name": None,
    "version": "0.1.0",
    "description": "",
    "settings": {
        "default_bbox": [-111.9, 40.5, -111.6, 40.8],
        "default_crs": "EPSG:4326",
    },
    "layers": {
        "source/example": {
            "uri": "https://data.folia.sh/@usgs/3dep/wasatch-10m.tif",
            "type": "raster",
            "description": "Replace with your data source",
        },
    },
}


@click.command()
@click.argument("name")
@click.option("--dir", "directory", type=click.Path(), default=None, help="Directory to create in (default: ./<name>)")
def init(name: str, directory: str):
    """Scaffold a new folia workspace.

    Creates a directory with a starter folia.yaml.
    """
    target = Path(directory) if directory else Path.cwd() / name
    target.mkdir(parents=True, exist_ok=True)

    spec = dict(TEMPLATE)
    spec["name"] = name

    yaml_path = target / "folia.yaml"
    if yaml_path.exists():
        click.echo(f"folia.yaml already exists in {target}", err=True)
        raise SystemExit(1)

    yaml_path.write_text(yaml.dump(spec, default_flow_style=False, sort_keys=False))
    click.echo(f"Created {yaml_path}")
    click.echo(f"\nNext steps:")
    click.echo(f"  cd {name}")
    click.echo(f"  # edit folia.yaml")
    click.echo(f"  folia deploy")
