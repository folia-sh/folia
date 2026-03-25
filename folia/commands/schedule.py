"""Schedule management commands for the folia CLI."""

import click
import httpx

from folia.client import FoliaClient


@click.group()
def schedule():
    """Manage workspace schedules.

    Schedules run workspace layers on a cron-based cadence.
    """
    pass


@schedule.command("list")
@click.option("--workspace", "-w", default=None, help="Filter by workspace name")
def schedule_list(workspace):
    """List all schedules."""
    client = FoliaClient()
    try:
        data = client.list_schedules(workspace=workspace)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    if not data:
        click.echo("No schedules found.")
        return

    for sched in data:
        sid = sched.get("id", "?")
        ws = sched.get("workspace", "-")
        cron = sched.get("cron", "-")
        enabled = "enabled" if sched.get("enabled", True) else "disabled"
        layers = sched.get("layers", [])
        layers_str = ", ".join(layers) if layers else "all"
        click.echo(f"  {sid}  {ws:<20} {cron:<20} {enabled}  [{layers_str}]")


@schedule.command("create")
@click.argument("workspace")
@click.option("--cron", required=True, help="Cron expression (e.g. '0 6 * * *')")
@click.option("--layers", default=None, help="Comma-separated layer names (default: all)")
def schedule_create(workspace, cron, layers):
    """Create a new schedule for a workspace."""
    payload = {
        "workspace": workspace,
        "cron": cron,
    }
    if layers:
        payload["layers"] = [l.strip() for l in layers.split(",")]

    client = FoliaClient()
    try:
        result = client.create_schedule(payload)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        elif e.response.status_code == 404:
            click.echo(f"Workspace not found: {workspace}", err=True)
        elif e.response.status_code == 422:
            click.echo(f"Invalid schedule: {e.response.text}", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    click.echo(f"Created schedule {result.get('id')} for {workspace}.")
    click.echo(f"  Cron: {cron}")


@schedule.command("delete")
@click.argument("schedule_id")
@click.confirmation_option(prompt="Are you sure you want to delete this schedule?")
def schedule_delete(schedule_id):
    """Delete a schedule."""
    client = FoliaClient()
    try:
        client.delete_schedule(schedule_id)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            click.echo(f"Schedule not found: {schedule_id}", err=True)
        elif e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    click.echo(f"Deleted schedule {schedule_id}.")
