# Claude Code and Go HTTP Server

This guide explains how to create and deploy an instance with [Claude Code](https://code.claude.com/docs) and a simple Go-based HTTP web server.
The HTTP server is the main process of the instance.
The instance loads the [sandbox plugin](https://unikraft.com/docs/plugins/sandbox), so you start Claude Code with `unikraft instance exec`.
To run this example, follow these steps:

1. Install the [unikraft CLI](https://unikraft.com/docs/cli).
   You need a [BuildKit](https://github.com/moby/buildkit) builder. The easiest way to get one is via [Docker](https://docs.docker.com/engine/install/).
   Alternatively, you can also directly set up and use BuildKit, see the [quick start](https://github.com/moby/buildkit#quick-start).

2. Clone the [`examples` repository](https://github.com/unikraft-cloud/examples) and `cd` into the `examples/claude-code-httpserver-go` directory:

   ```bash
   git clone https://github.com/unikraft-cloud/examples
   cd examples/claude-code-httpserver-go/
   ```

Make sure to log into Unikraft Cloud and pick a [metro](https://unikraft.com/docs/platform/metros) close to you.
This guide uses `fra` (Frankfurt, 🇩🇪):

```bash title="unikraft"
unikraft login
```

When done, invoke the following command to deploy this app on Unikraft Cloud:

```bash title="unikraft"
unikraft build . --output <my-org>/claude-code-httpserver-go:latest
unikraft run --metro fra \
  -m 4G \
  -p 443:8080/tls+http \
  --plugin name=sandbox,image=plugins/sandbox:latest \
  --image <my-org>/claude-code-httpserver-go:latest
```

Make sure to replace `<my-org>` with your username / org-name.

Use `curl` to query the HTTP server, with the address from the output of `unikraft run`:

```bash
curl https://<instance-fqdn>
```

```text
Hello, World!
```

Start Claude Code in the instance, with the instance name from the output of `unikraft run`:

```bash title="unikraft"
unikraft instance exec <instance-name> -- claude
```

Claude Code asks you to log in when it starts.
To use an API key instead, give it to the command:

```bash title="unikraft"
unikraft instance exec -e ANTHROPIC_API_KEY="...." <instance-name> -- claude
```

You can list information about the instance by running:

```bash title="unikraft"
unikraft instances list
```

When done, you can remove the instance:

```bash title="unikraft"
unikraft instances delete <instance-name>
```

## Learn more

Use the `--help` option for detailed information on using Unikraft Cloud:

```bash title="unikraft"
unikraft --help
```

Or visit the [CLI Reference](https://unikraft.com/docs/cli/unikraft).
