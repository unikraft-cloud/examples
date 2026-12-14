# Node AllKaraoke

[Allkaraoke](https://github.com/Asvarox/allkaraoke) offers an ultrastar deluxe-like online platform for karaoke.

To run this example, follow these steps:

1. Install the [unikraft CLI](https://unikraft.com/docs/cli).
   You need a [BuildKit](https://github.com/moby/buildkit) builder. The easiest way to get one is via [Docker](https://docs.docker.com/engine/install/).
   Alternatively, you can also directly set up and use BuildKit, see the [quick start](https://github.com/moby/buildkit#quick-start).
   `unikraft build` builds the image for every architecture in the `Kraftfile`.
   An architecture other than the one of your machine needs [QEMU](https://docs.docker.com/build/building/multi-platform/#qemu), or pass `--arch x86_64` to build for `x86_64` only.

2. Clone the [`examples` repository](https://github.com/unikraft-cloud/examples) and `cd` into the `examples/node24-karaoke` directory:

   ```bash
   git clone https://github.com/unikraft-cloud/examples
   cd examples/node24-karaoke/
   ```

Make sure to log into Unikraft Cloud and pick a [metro](https://unikraft.com/docs/platform/metros) close to you.
This guide uses `fra` (Frankfurt, 🇩🇪):

```bash title="unikraft"
unikraft login
```

When done, invoke the following command to deploy this app on Unikraft Cloud:

```bash title="unikraft"
unikraft build . --output <my-org>/node24-karaoke:latest
unikraft run --metro fra \
  -m 2G \
  -p 443:8080/tls+http \
  --scale-to-zero policy=on,cooldown-time=2000,stateful=true \
  --image <my-org>/node24-karaoke:latest
```

The output shows the instance address and other details:

```ansi title="unikraft"
metro:        fra
name:         node24-karaoke-9lw5q
uuid:         e5f6a7b8-c9d0-1234-efab-345678901234
state:        starting
image:        <my-org>/node24-karaoke
resources:
  memory:     2GiB
  vcpus:      1
service:
  uuid:       ef4112f8-10fc-fe6e-f48c-43a6623ec878
  name:       wild-song-p5q2nrwx
  domains:
  - fqdn:     wild-song-p5q2nrwx.fra.unikraft.app
networks:
- uuid:       cf5f3cbb-abf5-632e-3dd6-2de91885c6d9
  private-ip: 10.0.3.8
  mac:        12:b0:30:64:22:f9
timestamps:
  created:    just now
```

In this case, the instance name is `node24-karaoke-9lw5q` and the address is `https://wild-song-p5q2nrwx.fra.unikraft.app`.
They're different for each run.

Use `curl` to query the Unikraft Cloud instance of the AllKaraoke instance:

```bash
curl https://wild-song-p5q2nrwx.fra.unikraft.app
```

```text
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <link rel="icon" href="/favicon.ico" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>AllKaraoke.Party - Free Online Karaoke</title>
    ...
  </head>
  ...
</html>
```

You can list information about the instance by running:

```bash title="unikraft"
unikraft instances list
```

```ansi title="unikraft"
METRO  NAME                  STATE    IMAGE                    ARGS  MEMORY  VCPUS  FQDN                                 CREATED
fra    node24-karaoke-9lw5q  running  <my-org>/node24-karaoke        2GiB    1      wild-song-p5q2nrwx.fra.unikraft.app  2 minutes ago
```

When done, you can remove the instance:

```bash title="unikraft"
unikraft instances delete node24-karaoke-9lw5q
```

## Customize your app

To customize the app, update the files in the repository, listed below:

* `Kraftfile`: the Unikraft Cloud specification
* `Dockerfile`: the Docker-specified app filesystem
* `entrypoint.sh`: the shell script used to start the AllKaraoke server

Lines in the `Kraftfile` have the following roles:

* `spec: v0.7`: The current `Kraftfile` specification version is `0.7`.

* `targets`: Build the app for the `kraftcloud/x86_64` and `kraftcloud/arm64` targets.

* `rootfs`: Build the app root filesystem.
  `source: ./Dockerfile` means the filesystem is built using the `Dockerfile`.
  `format: erofs` means the filesystem type is [EROFS](https://erofs.docs.kernel.org/).

* `cmd: ["/entrypoint.sh"]`: Use `/entrypoint.sh` as the starting command of the instance.

Lines in the `Dockerfile` have the following roles:

* `FROM --platform=$BUILDPLATFORM node:24-bookworm-slim AS build`: Build the AllKaraoke project using the Node.js 24 Bookworm slim image.
  The built files are static, so this stage runs on the architecture of the build machine.

* `RUN git fetch ...; pnpm install; pnpm build`: Get a fixed commit of the AllKaraoke repository, install the dependencies from its lockfile, and build it for production.

* `FROM node:24-bookworm-slim AS rootfs`: Use a fresh Node.js 24 Bookworm slim image of the target architecture to prepare the app filesystem.

* `RUN ... npm install -g serve@14.2.7`: Install `lddtree`, which finds the libraries that a binary needs, and the `serve` static file server.

* `COPY ...`: Copy the built AllKaraoke artifacts and the entrypoint script.

* `RUN ...`: Copy the `node` and `sh` binaries, the libraries that they need, `serve`, the built artifacts, and the entrypoint script to `/rootfs`.
  Then make sure that `serve` starts in `/rootfs`.

* `FROM scratch`: Build the runtime filesystem from a minimal base image.

* `COPY --from=rootfs /rootfs /`: Copy the prepared files to the app filesystem.

The following options are available for customizing the app:

* If you want to use a different version of AllKaraoke, update the commit in the `git fetch` command in the `Dockerfile`.

* If you want to add extra files, you need to copy them into the filesystem using the `COPY` command in the `Dockerfile`.

* If you want to change the startup behavior, update the `entrypoint.sh` script.

* More extensive changes may require extending the `Dockerfile` ([see `Dockerfile` syntax reference](https://docs.docker.com/engine/reference/builder/)).

## Learn more

- [Allkaraoke official deployment](https://allkaraoke.party/)
- [Unikraft Cloud's Documentation](https://unikraft.cloud/docs/)
- [Building `Dockerfile` images with `Buildkit`](https://unikraft.org/guides/building-dockerfile-images-with-buildkit)


Use the `--help` option for detailed information on using Unikraft Cloud:

```bash title="unikraft"
unikraft --help
```

Or visit the [CLI Reference](https://unikraft.com/docs/cli/unikraft).
