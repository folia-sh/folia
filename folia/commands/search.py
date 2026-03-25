"""Catalog search command for the folia CLI."""

import click
import httpx

from folia.client import FoliaClient


@click.command()
@click.argument("query")
@click.option("--limit", "-n", default=20, help="Max results to return")
@click.option("--format", "fmt", default=None, help="Filter by format (e.g. cog, parquet, pmtiles)")
@click.option("--domain", default=None, help="Filter by domain (e.g. geo, tabular)")
def search(query, limit, fmt, domain):
    """Search the folia data catalog.

    Examples:

        folia search "elevation"
        folia search "landcover" --format cog --limit 5
    """
    client = FoliaClient()
    filters = {}
    if fmt:
        filters["format"] = fmt
    if domain:
        filters["domain"] = domain

    try:
        data = client.search(query, limit=limit, **filters)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    results = data.get("results", data) if isinstance(data, dict) else data
    total = data.get("total") if isinstance(data, dict) else None

    if not results:
        click.echo(f'No results for "{query}".')
        return

    if total is not None:
        click.echo(f"Found {total} results (showing {len(results)}):\n")
    else:
        click.echo(f"Results:\n")

    for item in results:
        name = item.get("name") or item.get("id", "?")
        desc = item.get("description", "")
        owner = item.get("owner", "")
        prefix = f"@{owner}/" if owner else ""
        click.echo(f"  {prefix}{name}")
        if desc:
            click.echo(f"    {desc}")
