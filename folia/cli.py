"""folia CLI entry point."""

import click

from folia import __version__
from folia.commands.auth import auth
from folia.commands.deploy import deploy
from folia.commands.init import init
from folia.commands.ops import ops
from folia.commands.profile import profile
from folia.commands.runs import runs
from folia.commands.schedule import schedule
from folia.commands.search import search
from folia.commands.status import status


@click.group()
@click.version_option(version=__version__, prog_name="folia")
def main():
    """folia - declarative geospatial platform.

    Define data sources, computations, and visualizations in YAML.
    The platform handles execution.

    Quickstart:

        folia init my-workspace
        cd my-workspace
        folia deploy
    """
    pass


main.add_command(init)
main.add_command(deploy)
main.add_command(status)
main.add_command(runs)
main.add_command(schedule)
main.add_command(search)
main.add_command(ops)
main.add_command(auth)
main.add_command(profile)
