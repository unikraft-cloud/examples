# Docker Engine

This example runs the [Docker Engine](https://docs.docker.com/engine/) inside a Unikraft Cloud instance.
The instance starts `dockerd` and then runs ordinary Docker containers, here an [Nginx](https://nginx.org) web server.

Use it when your workload needs Docker itself, for example a CI job, an agent sandbox, or a tool that calls `docker run` or `docker compose`.
To deploy a single app, you don't need this: Unikraft Cloud builds your `Dockerfile` into an instance directly, which is faster and uses less memory.

To run this example, follow these steps:

1. Install the [unikraft CLI](https://unikraft.com/docs/cli).
   You need a [BuildKit](https://github.com/moby/buildkit) builder. The easiest way to get one is via [Docker](https://docs.docker.com/engine/install/).
   Alternatively, you can also directly set up and use BuildKit, see the [quick start](https://github.com/moby/buildkit#quick-start).

2. Clone the [`examples` repository](https://github.com/unikraft-cloud/examples) and `cd` into the `examples/docker-engine/` directory:

   ```bash
   git clone https://github.com/unikraft-cloud/examples
   cd examples/docker-engine/
   ```

Make sure to log into Unikraft Cloud and pick a [metro](https://unikraft.com/docs/platform/metros) close to you.
This guide uses `fra` (Frankfurt, 🇩🇪):

```bash title="unikraft"
unikraft login
```

When done, invoke the following command to deploy this app on Unikraft Cloud:

```bash title="unikraft"
unikraft build . --output <my-org>/docker-engine:latest
unikraft run --metro fra \
  -m 2G \
  -p 443:8080/tls+http \
  --scale-to-zero policy=off \
  --image <my-org>/docker-engine:latest
```

The output shows the instance address and other details:

```ansi title="unikraft"
metro:        fra
name:         docker-engine-k3x9a
uuid:         5c1f7e0a-3b52-4d8e-9a61-0f2c4b7d8e19
state:        starting
image:        <my-org>/docker-engine
resources:
  memory:     2048MiB
  vcpus:      1
service:
  uuid:       0e6b2a41-7c3d-4f59-b812-6a9d3e5f1c27
  name:       small-sound-hfxm1kuj
  domains:
  - fqdn:     small-sound-hfxm1kuj.fra.unikraft.app
networks:
- uuid:       8d2f6c13-5e7a-4b90-a3c4-1f8e9b0d2a65
  private-ip: 10.0.0.112
  mac:        12:b0:4e:7a:19:c3
timestamps:
  created:    just now
```

In this case, the instance name is `docker-engine-k3x9a` and the address is `small-sound-hfxm1kuj.fra.unikraft.app`.
They're different for each run.

The instance needs a few seconds to start `dockerd` and to pull the `nginx:alpine` image.
Then use `curl` to query the Nginx container through the instance:

```bash
curl https://small-sound-hfxm1kuj.fra.unikraft.app
```

```html
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
[...]
```

To see the output of `dockerd` and of the container, look at the instance logs:

```bash title="unikraft"
unikraft instances logs docker-engine-k3x9a
```

You can list information about the instance by running:

```bash title="unikraft"
unikraft instances list
```

```ansi title="unikraft"
METRO  NAME                 STATE    IMAGE                   ARGS  MEMORY  VCPUS  FQDN                                   CREATED
fra    docker-engine-k3x9a  running  <my-org>/docker-engine        2.0GiB  1      small-sound-hfxm1kuj.fra.unikraft.app  1 minute ago
```

When done, you can remove the instance:

```bash title="unikraft"
unikraft instances delete docker-engine-k3x9a
```

## How it works

The image is Debian with the Docker Engine, the Docker CLI, and the Buildx and Compose plugins installed.
Three settings make Docker work on the Unikraft Cloud guest kernel:

* `wrapper.sh` mounts the cgroup v2 hierarchy at `/sys/fs/cgroup` if it isn't mounted yet.
  Docker needs it to manage containers.
* `wrapper.sh` mounts a `tmpfs` at `/var/lib/docker`.
  The root filesystem of the instance is an overlay, and Docker can't keep its images and containers on an overlay.
* The guest kernel has no `nftables`, no IPv6 firewall, and no `iptables` `raw` table.
  The `Dockerfile` selects the legacy `iptables` backend, and `daemon.json` turns off IPv6 and the `raw` table rules with `"allow-direct-routing": true`.

After `dockerd` is ready, `wrapper.sh` runs the command that comes after it in the `Kraftfile`.
The instance stops when that command exits.

## Run your own containers

To run something else, change the command after `/usr/bin/wrapper.sh` in the `Kraftfile` and build again.
For example, to run a Compose project, copy its `compose.yaml` into the image in the `Dockerfile`:

```dockerfile
COPY ./compose.yaml /app/compose.yaml
```

and start it in the foreground from the `Kraftfile`:

```yaml
cmd: ["/usr/bin/wrapper.sh", "docker", "compose", "-f", "/app/compose.yaml", "up", "--menu=false"]
```

Publish the ports of your containers with `-p` or `ports:` as usual, and map them with `-p` in `unikraft run`.
Containers can also use `--network host` to listen on the instance ports directly.

## Limitations

* Images and containers live in memory.
  Give the instance enough memory for `dockerd`, the images you pull, and the containers you run.
  Set the size of the `tmpfs` with the `DOCKER_STORAGE_SIZE` environment variable, for example `-e DOCKER_STORAGE_SIZE=4G`.
  The default is `1G`.
* Nothing persists across a restart of the instance.
  `dockerd` pulls the images again each time the instance starts, so keep scale-to-zero off.
* IPv6 isn't available to containers.

## Learn more

Use the `--help` option for detailed information on using Unikraft Cloud:

```bash title="unikraft"
unikraft --help
```

Or visit the [CLI Reference](https://unikraft.com/docs/cli/unikraft).
