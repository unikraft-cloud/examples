"""End-to-end test for the ``claude-code-httpserver-go`` example.

Mirrors the manual steps from ``claude-code-httpserver-go/README.md``:

1. ``unikraft build . --output <prefix>/claude-code-httpserver-go:<tag>``
2. ``unikraft run --metro <metro> -m 4G -p 443:8080/tls+http
   --plugin name=sandbox,image=plugins/sandbox:latest --image ...``
3. ``curl https://<instance-url>`` and assert "Hello, World!".
4. ``unikraft instance exec <name> -- claude --version`` to verify that
   Claude Code runs in the instance.
"""

from __future__ import annotations

from _testlib.unikraft import extract_instance_name, extract_instance_url


def test_claude_code_httpserver_go(
    build_image, run_instance, http, wait_instance, unikraft
):
    """Build, deploy, query the server, and run Claude Code."""
    image = build_image("claude-code-httpserver-go", "claude-code-httpserver-go")

    instance = run_instance(
        image,
        publish=["443:8080/tls+http"],
        memory="4G",
        extra_args=["--plugin", "name=sandbox,image=plugins/sandbox:latest"],
    )

    url = extract_instance_url(instance)
    assert url, f"could not determine instance URL from: {instance!r}"

    name = extract_instance_name(instance)
    wait_instance(name, "running")

    resp = http(url)
    assert resp.status_code == 200
    assert "Hello, World!" in resp.text

    result = unikraft.run(["instances", "exec", name, "--", "claude", "--version"])
    assert "Claude Code" in result.stdout
