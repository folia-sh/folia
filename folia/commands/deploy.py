"""Deploy a workspace to the folia platform."""

from pathlib import Path

import click
import yaml

from folia.client import FoliaClient


@click.command()
@click.argument("path", default=".", type=click.Path(exists=True))
@click.option("--dry-run", is_flag=True, help="Show what would be deployed without deploying")
def deploy(path: str, dry_run: bool):
    """Deploy a workspace to the folia platform.

    Reads folia.yaml from PATH (default: current directory) and pushes
    it to the platform. The platform provisions compute, storage, and
    serving based on the spec.
    """
    target = Path(path)
    yaml_path = target / "folia.yaml" if target.is_dir() else target

    if not yaml_path.exists():
        click.echo(f"No folia.yaml found at {yaml_path}", err=True)
        raise SystemExit(1)

    with open(yaml_path) as f:
        spec = yaml.safe_load(f)

    name = spec.get("name", yaml_path.parent.name)

    if dry_run:
        layers = spec.get("layers", {})
        views = spec.get("views", [])
        click.echo(f"Workspace: {name}")
        click.echo(f"Layers:    {len(layers)}")
        click.echo(f"Views:     {len(views)}")
        click.echo(f"\nDry run - nothing deployed.")
        return

    client = FoliaClient()
    click.echo(f"Deploying {name}...")

    try:
        result = client.deploy(spec)
        url = result.get("url", f"https://data.folia.sh/@{result.get('owner', 'you')}/{name}")
        click.echo(f"Deployed: {url}")
    except Exception as e:
        click.echo(f"Deploy failed: {e}", err=True)
        raise SystemExit(1)
