"""End-to-end test for the ``claude-code`` example.

Mirrors the manual steps from ``claude-code/README.md``:

1. ``unikraft build . --output <prefix>/claude-code:<tag>``
2. ``unikraft run --metro <metro> -m 4G
   --plugin name=sandbox,image=plugins/sandbox:latest --image ...``
3. ``unikraft instance exec <name> -- claude --version`` to verify that
   Claude Code runs in the instance.
"""

from __future__ import annotations

from _testlib.unikraft import extract_instance_name


def test_claude_code(build_image, run_instance, wait_instance, unikraft):
    """Build, deploy, and run Claude Code through the sandbox plugin."""
    image = build_image("claude-code", "claude-code")

    instance = run_instance(
        image,
        memory="4G",
        extra_args=["--plugin", "name=sandbox,image=plugins/sandbox:latest"],
    )

    name = extract_instance_name(instance)
    wait_instance(name, "running")

    result = unikraft.run(["instances", "exec", name, "--", "claude", "--version"])
    assert "Claude Code" in result.stdout
