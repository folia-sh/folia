"""Authentication commands for the folia CLI."""

import time

import click
import httpx

from folia.client import (
    AUTH_FILE,
    clear_auth,
    get_api_url,
    get_auth_headers,
    save_auth,
)


@click.group()
def auth():
    """Manage authentication with the folia platform."""
    pass


@auth.command()
def login():
    """Log in to folia using device code flow.

    Opens a browser to authenticate, then saves the token locally.
    """
    base = get_api_url()

    try:
        r = httpx.post(f"{base}/v1/auth/device", timeout=15.0)
        r.raise_for_status()
    except httpx.HTTPStatusError as e:
        click.echo(f"Failed to start login: {e.response.status_code} {e.response.text}", err=True)
        raise SystemExit(1)
    except httpx.ConnectError:
        click.echo(f"Could not reach {base}. Check your connection.", err=True)
        raise SystemExit(1)

    data = r.json()
    verification_url = data.get("verification_uri_complete") or data.get("verification_uri", "")
    user_code = data.get("user_code", "")
    device_code = data.get("device_code", "")
    interval = data.get("interval", 5)
    expires_in = data.get("expires_in", 300)

    click.echo(f"Open this URL in your browser:\n")
    click.echo(f"  {verification_url}\n")
    if user_code:
        click.echo(f"Enter code: {user_code}\n")
    click.echo("Waiting for authorization...")

    deadline = time.time() + expires_in

    while time.time() < deadline:
        time.sleep(interval)

        try:
            poll = httpx.post(
                f"{base}/v1/auth/token",
                json={"device_code": device_code, "grant_type": "urn:ietf:params:oauth:grant-type:device_code"},
                timeout=15.0,
            )
        except httpx.ConnectError:
            continue

        if poll.status_code == 200:
            token_data = poll.json()
            token = token_data.get("access_token", "")
            user = token_data.get("user")
            save_auth(token, user=user)
            name = user.get("name", "you") if user else "you"
            click.echo(f"Logged in as {name}.")
            return

        # authorization_pending means keep polling
        body = poll.json() if poll.headers.get("content-type", "").startswith("application/json") else {}
        error = body.get("error", "")

        if error == "authorization_pending":
            continue
        elif error == "slow_down":
            interval += 1
            continue
        elif error == "expired_token":
            click.echo("Login timed out. Please try again.", err=True)
            raise SystemExit(1)
        elif error == "access_denied":
            click.echo("Login was denied.", err=True)
            raise SystemExit(1)
        else:
            click.echo(f"Unexpected response: {poll.status_code} {poll.text}", err=True)
            raise SystemExit(1)

    click.echo("Login timed out. Please try again.", err=True)
    raise SystemExit(1)


@auth.command()
def logout():
    """Log out and clear saved credentials."""
    clear_auth()
    click.echo("Logged out.")


@auth.command()
def status():
    """Show current authentication status."""
    headers = get_auth_headers()

    if not headers:
        click.echo("Not logged in.")
        click.echo(f"Run: folia auth login")
        return

    base = get_api_url()
    try:
        r = httpx.get(f"{base}/v1/profile", headers=headers, timeout=15.0)
        r.raise_for_status()
        profile = r.json()
        click.echo(f"Logged in as {profile.get('name', 'unknown')}")
        email = profile.get("email")
        if email:
            click.echo(f"Email: {email}")
        click.echo(f"Token: {AUTH_FILE}")
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 401:
            click.echo("Token is expired or invalid.")
            click.echo(f"Run: folia auth login")
        else:
            click.echo(f"Error checking auth: {e.response.status_code}", err=True)
    except httpx.ConnectError:
        click.echo(f"Could not reach {base}. Token file exists at {AUTH_FILE}.", err=True)
