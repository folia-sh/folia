"""Workspace status command for the folia CLI."""

from pathlib import Path

import click
import httpx
import yaml

from folia.client import FoliaClient


@click.command()
@click.argument("path", default=".", type=click.Path(exists=True))
def status(path):
    """Show the status of the current workspace.

    Reads folia.yaml to identify the workspace, then queries the platform
    for the latest deployment and run status.
    """
    target = Path(path)
    yaml_path = target / "folia.yaml" if target.is_dir() else target

    if not yaml_path.exists():
        click.echo("No folia.yaml found. Run this from a workspace directory.", err=True)
        raise SystemExit(1)

    with open(yaml_path) as f:
        spec = yaml.safe_load(f)

    name = spec.get("name", yaml_path.parent.name)
    layers = spec.get("layers", {})
    click.echo(f"Workspace: {name}")
    click.echo(f"Layers:    {len(layers)} defined locally")

    client = FoliaClient()

    # Fetch remote workspace info
    try:
        ws = client.get_workspace(name)
        remote_status = ws.get("status", "unknown")
        click.echo(f"Remote:    {remote_status}")
        url = ws.get("url")
        if url:
            click.echo(f"URL:       {url}")
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            click.echo(f"Remote:    not deployed")
            click.echo(f"\nRun: folia deploy")
            return
        elif e.response.status_code == 401:
            click.echo(f"Remote:    not logged in")
            click.echo(f"\nRun: folia auth login")
            return
        else:
            click.echo(f"Remote:    error ({e.response.status_code})", err=True)
            return

    # Fetch latest runs for this workspace
    try:
        runs = client.list_runs(workspace=name, limit=3)
    except httpx.HTTPStatusError:
        runs = []

    if runs:
        click.echo(f"\nRecent runs:")
        for run in runs:
            run_id = run.get("id", "?")
            run_status = run.get("status", "unknown")
            created = run.get("created_at", "")
            click.echo(f"  {run_id}  {run_status:<12} {created}")
    else:
        click.echo(f"\nNo recent runs.")
