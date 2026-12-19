# Security policy

## Reporting a vulnerability

Please report it privately through GitHub: the **Security** tab, then **Report a vulnerability**. Don't open a
public issue for it. Include what you found, the version, how to reproduce it, and what it lets an attacker do.

This is a small project maintained by one person, so I can't promise a fixed response time.

## What counts

- Getting past the bastion's single sign-on or one-time code to reach the editor session.
- The forwarder reaching a host, port or user other than the one it was set up for.
- Anything in the install scripts that leaves a secret, socket or port exposed beyond what `docs/03-security.md` says.
- Another user's session or files reachable in the multi-user setup.

Not in scope: anything that needs the attacker to already control the host, the data directory or the secrets the
service is configured with.
