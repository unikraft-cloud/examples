"""End-to-end test for the ``docker-engine`` example.

Mirrors the manual steps from ``docker-engine/README.md``:

1. ``unikraft build . --output <prefix>/docker-engine:<tag>``
2. ``unikraft run --metro <metro> -m 2G -p 443:8080/tls+http
   --scale-to-zero policy=off --image ...``
3. ``curl https://<instance-url>`` and assert the Nginx welcome page that the
   container inside the instance serves.
"""

from __future__ import annotations

from _testlib.unikraft import extract_instance_name, extract_instance_url


def test_docker_engine_runs_nginx_container(build_image, run_instance, http, wait_instance):
    image = build_image("docker-engine", "docker-engine")

    instance = run_instance(
        image,
        publish=["443:8080/tls+http"],
        memory="2G",
        scale_to_zero={"policy": "off"},
    )

    url = extract_instance_url(instance)
    assert url, f"could not determine instance URL from: {instance!r}"

    wait_instance(extract_instance_name(instance), "running")

    # dockerd must start and pull nginx:alpine before the container answers.
    resp = http(url, retries=60, backoff=2.0)
    assert resp.status_code == 200
    assert "Welcome to nginx" in resp.text
