# stdlib-only Python on Alpine, nothing added. Dependabot bumps the digest; `apk upgrade` picks up fixes the base lags behind on.
FROM python:3.15-alpine@sha256:0f9552bb28711333da16915ec146f5e6bb44a7fdac9ced15dc17c2e0206346dd
RUN apk upgrade --no-cache && pip uninstall -y pip setuptools wheel
COPY forward.py /srv/forward.py
LABEL org.opencontainers.image.title="codelikehome-forwarder" \
      org.opencontainers.image.description="Relays a TCP port to a Unix socket so a bastion on a private network can reach an editor that has no TCP listener" \
      org.opencontainers.image.licenses="MIT"
# The compose file sets `user:` to the editor's uid so the relay may open the mode-600 socket; no user is baked in.
ENV PYTHONUNBUFFERED=1
EXPOSE 8443
CMD ["python", "/srv/forward.py"]
