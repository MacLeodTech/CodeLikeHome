"""The forwarder image must pick up Alpine's security fixes, which the pinned base digest alone does not."""

import pathlib

DOCKERFILE = pathlib.Path(__file__).resolve().parent.parent / "forwarder" / "Dockerfile"


def test_image_upgrades_base_packages():
    runs = [line for line in DOCKERFILE.read_text().splitlines() if line.startswith("RUN ")]
    assert any("apk upgrade --no-cache" in line for line in runs)
