"""Run history commands for the folia CLI."""

import click
import httpx

from folia.client import FoliaClient


@click.group(invoke_without_command=True)
@click.option("--workspace", "-w", default=None, help="Filter by workspace name")
@click.option("--limit", "-n", default=20, help="Number of runs to show")
@click.pass_context
def runs(ctx, workspace, limit):
    """List and inspect compute runs.

    Without a subcommand, lists recent runs.
    """
    if ctx.invoked_subcommand is None:
        _list_runs(workspace, limit)


def _list_runs(workspace, limit):
    """List recent runs."""
    client = FoliaClient()
    try:
        data = client.list_runs(workspace=workspace, limit=limit)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    if not data:
        click.echo("No runs found.")
        return

    for run in data:
        run_id = run.get("id", "?")
        status = run.get("status", "unknown")
        ws = run.get("workspace", "-")
        created = run.get("created_at", "")
        duration = run.get("duration_s")
        dur_str = f" ({duration}s)" if duration else ""
        click.echo(f"  {run_id}  {status:<12} {ws:<20} {created}{dur_str}")


@runs.command("show")
@click.argument("run_id")
def runs_show(run_id):
    """Show details for a specific run."""
    client = FoliaClient()
    try:
        data = client.get_run(run_id)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            click.echo(f"Run not found: {run_id}", err=True)
        elif e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    click.echo(f"Run:       {data.get('id')}")
    click.echo(f"Status:    {data.get('status')}")
    click.echo(f"Workspace: {data.get('workspace', '-')}")
    click.echo(f"Created:   {data.get('created_at', '-')}")
    finished = data.get("finished_at")
    if finished:
        click.echo(f"Finished:  {finished}")
    duration = data.get("duration_s")
    if duration:
        click.echo(f"Duration:  {duration}s")
    error = data.get("error")
    if error:
        click.echo(f"Error:     {error}")
    layers = data.get("layers")
    if layers:
        click.echo(f"\nLayers processed:")
        for layer in layers:
            if isinstance(layer, dict):
                click.echo(f"  - {layer.get('name', layer)}")
            else:
                click.echo(f"  - {layer}")


@runs.command("cancel")
@click.argument("run_id")
def runs_cancel(run_id):
    """Cancel a running job."""
    client = FoliaClient()
    try:
        client.cancel_run(run_id)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            click.echo(f"Run not found: {run_id}", err=True)
        elif e.response.status_code == 409:
            click.echo(f"Run {run_id} is not in a cancellable state.", err=True)
        elif e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    click.echo(f"Cancelled run {run_id}.")


@runs.command("logs")
@click.argument("run_id")
def runs_logs(run_id):
    """Show logs for a run."""
    client = FoliaClient()
    try:
        text = client.get_run_logs(run_id)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            click.echo(f"Run not found: {run_id}", err=True)
        elif e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    if text:
        click.echo(text)
    else:
        click.echo("No logs available.")
