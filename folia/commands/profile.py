"""User profile commands for the folia CLI."""

import click
import httpx

from folia.client import FoliaClient


@click.group(invoke_without_command=True)
@click.pass_context
def profile(ctx):
    """Show or update your folia profile."""
    if ctx.invoked_subcommand is None:
        _show_profile()


def _show_profile():
    """Fetch and display the current user profile."""
    client = FoliaClient()
    try:
        data = client.get_profile()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    click.echo(f"Name:        {data.get('name', '-')}")
    click.echo(f"Email:       {data.get('email', '-')}")
    click.echo(f"Username:    {data.get('username', '-')}")
    bio = data.get("bio")
    if bio:
        click.echo(f"Bio:         {bio}")
    affiliation = data.get("affiliation")
    if affiliation:
        click.echo(f"Affiliation: {affiliation}")
    created = data.get("created_at")
    if created:
        click.echo(f"Joined:      {created}")


@profile.command("set")
@click.option("--bio", default=None, help="Short bio")
@click.option("--affiliation", default=None, help="Organization or institution")
@click.option("--name", default=None, help="Display name")
def profile_set(bio, affiliation, name):
    """Update profile fields."""
    updates = {}
    if bio is not None:
        updates["bio"] = bio
    if affiliation is not None:
        updates["affiliation"] = affiliation
    if name is not None:
        updates["name"] = name

    if not updates:
        click.echo("Nothing to update. Use --bio, --affiliation, or --name.", err=True)
        raise SystemExit(1)

    client = FoliaClient()
    try:
        data = client.update_profile(updates)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    click.echo("Profile updated.")
    for key, value in updates.items():
        click.echo(f"  {key}: {value}")
