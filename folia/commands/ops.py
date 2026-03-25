"""Operation browsing commands for the folia CLI."""

import click
import httpx

from folia.client import FoliaClient


@click.group(invoke_without_command=True)
@click.option("--domain", "-d", default=None, help="Filter by domain (geo, tabular, temporal)")
@click.option("--category", "-c", default=None, help="Filter by category")
@click.pass_context
def ops(ctx, domain, category):
    """Browse available operations.

    Without a subcommand, lists all operations.
    """
    if ctx.invoked_subcommand is None:
        _list_ops(domain, category)


def _list_ops(domain, category):
    """List operations with optional filters."""
    client = FoliaClient()
    try:
        data = client.list_operations(domain=domain, category=category)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    if not data:
        click.echo("No operations found.")
        return

    # Group by domain if present
    by_domain = {}
    for op in data:
        d = op.get("domain", "other")
        by_domain.setdefault(d, []).append(op)

    for d, ops_list in sorted(by_domain.items()):
        click.echo(f"\n[{d}]")
        for op in ops_list:
            op_id = op.get("id") or op.get("name", "?")
            desc = op.get("description", "")
            cat = op.get("category", "")
            cat_str = f" ({cat})" if cat else ""
            click.echo(f"  {op_id:<30}{cat_str}")
            if desc:
                click.echo(f"    {desc}")


@ops.command("show")
@click.argument("op_id")
def ops_show(op_id):
    """Show details for a specific operation."""
    client = FoliaClient()
    try:
        data = client.get_operation(op_id)
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            click.echo(f"Operation not found: {op_id}", err=True)
        elif e.response.status_code == 401:
            click.echo("Not logged in. Run: folia auth login", err=True)
        else:
            click.echo(f"Error: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)

    click.echo(f"Operation: {data.get('id') or data.get('name')}")
    click.echo(f"Domain:    {data.get('domain', '-')}")
    cat = data.get("category")
    if cat:
        click.echo(f"Category:  {cat}")
    desc = data.get("description")
    if desc:
        click.echo(f"\n{desc}")

    inputs = data.get("inputs")
    if inputs:
        click.echo(f"\nInputs:")
        for inp in inputs:
            if isinstance(inp, dict):
                name = inp.get("name", "?")
                typ = inp.get("type", "")
                req = " (required)" if inp.get("required") else ""
                click.echo(f"  {name}: {typ}{req}")
                inp_desc = inp.get("description")
                if inp_desc:
                    click.echo(f"    {inp_desc}")
            else:
                click.echo(f"  {inp}")

    params = data.get("parameters") or data.get("params")
    if params:
        click.echo(f"\nParameters:")
        for param in params:
            if isinstance(param, dict):
                name = param.get("name", "?")
                typ = param.get("type", "")
                default = param.get("default")
                default_str = f" [default: {default}]" if default is not None else ""
                click.echo(f"  {name}: {typ}{default_str}")
                p_desc = param.get("description")
                if p_desc:
                    click.echo(f"    {p_desc}")
            else:
                click.echo(f"  {param}")

    outputs = data.get("outputs")
    if outputs:
        click.echo(f"\nOutputs:")
        for out in outputs:
            if isinstance(out, dict):
                click.echo(f"  {out.get('name', '?')}: {out.get('type', '')}")
            else:
                click.echo(f"  {out}")
