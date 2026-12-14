# FastAPI HTTP Server

This guide explains how to create and deploy a Python FastAPI web app.
To run this example, follow these steps:

1. Install the [unikraft CLI](https://unikraft.com/docs/cli).
   You need a [BuildKit](https://github.com/moby/buildkit) builder. The easiest way to get one is via [Docker](https://docs.docker.com/engine/install/).
   Alternatively, you can also directly set up and use BuildKit, see the [quick start](https://github.com/moby/buildkit#quick-start).
   `unikraft build` builds the image for every architecture in the `Kraftfile`.
   An architecture other than the one of your machine needs [QEMU](https://docs.docker.com/build/building/multi-platform/#qemu), or pass `--arch x86_64` to build for `x86_64` only.

1. Clone the [`examples` repository](https://github.com/unikraft-cloud/examples) and `cd` into the `examples/httpserver-python3.12-fastapi-0.121.3/` directory:

   ```bash
   git clone https://github.com/unikraft-cloud/examples
   cd examples/httpserver-python3.12-fastapi-0.121.3/
   ```

Make sure to log into Unikraft Cloud and pick a [metro](https://unikraft.com/docs/platform/metros) close to you.
This guide uses `fra` (Frankfurt, 🇩🇪):

```bash title="unikraft"
unikraft login
```

When done, invoke the following command to deploy this app on Unikraft Cloud:

```bash title="unikraft"
unikraft build . --output <my-org>/httpserver-python312-fastapi-01213:latest
unikraft run --metro fra \
  -m 512M \
  -p 443:8080/tls+http \
  --scale-to-zero policy=on,cooldown-time=1000 \
  --image <my-org>/httpserver-python312-fastapi-01213:latest
```

The output shows the instance address and other details:

```ansi title="unikraft"
metro:        fra
name:         httpserver-python312-fastapi-01213-0n84f
uuid:         5d7fc331-3c23-4953-b025-d152a872ea29
state:        starting
image:        <my-org>/httpserver-python312-fastapi-01213
resources:
  memory:     512MiB
  vcpus:      1
service:
  uuid:       ced3df54-64cc-9217-3441-e0b4995319f0
  name:       dry-water-0oexx89g
  domains:
  - fqdn:     dry-water-0oexx89g.fra.unikraft.app
networks:
- uuid:       66d1766f-0a03-8b62-eb1a-0adb09b07b1d
  private-ip: 10.0.1.69
  mac:        12:b0:a1:15:7c:4a
timestamps:
  created:    just now
```

In this case, the instance name is `httpserver-python312-fastapi-01213-0n84f` and the address is `https://dry-water-0oexx89g.fra.unikraft.app`.
They're different for each run.

Use `curl` to query the Unikraft Cloud instance of the Python FastAPI web app server:

```bash
curl https://dry-water-0oexx89g.fra.unikraft.app
```

```text
{"Hello":"World"}
```
You can list information about the instance by running:

```bash title="unikraft"
unikraft instances list
```

```ansi title="unikraft"
METRO  NAME                                      STATE    IMAGE                                        ARGS  MEMORY  VCPUS  FQDN                                 CREATED
fra    httpserver-python312-fastapi-01213-0n84f  standby  <my-org>/httpserver-python312-fastapi-01213        512MiB  1      dry-water-0oexx89g.fra.unikraft.app  2 minutes ago
```

When done, you can remove the instance:

```bash title="unikraft"
unikraft instances remove httpserver-python312-fastapi-01213-0n84f
```

## Customize your app

To customize the app, update the files in the repository, listed below:

* `server.py`: the entry point for the app
* `Kraftfile`: the Unikraft Cloud specification
* `Dockerfile`: the Docker-specified app filesystem

Lines in the `Kraftfile` have the following roles:

* `spec: v0.7`: The current `Kraftfile` specification version is `0.7`.

* `rootfs`: Build the app root filesystem.
  `source: ./Dockerfile` means the filesystem is built using the `Dockerfile`.
  `format: erofs` means the filesystem type is [EROFS](https://erofs.docs.kernel.org/).

* `cmd: ["/usr/local/bin/python3", "-m", "uvicorn", "src.server:app", "--host", "0.0.0.0", "--port", "8080"]`: Use this as the starting command of the instance.

Lines in the `Dockerfile` have the following roles:

* `FROM python:3.12-bookworm AS build`: Use the official Python 3.12 image as the build stage.
  The build uses the image for the target architecture (`x86_64` or `arm64`).

* `RUN ... apt-get install ... pax-utils`: Install `lddtree`, which finds the shared libraries that an executable needs.

* `RUN pip3 install ...`: Install the packages listed in `requirements.txt` for the target architecture.
  `requirements.txt` lists FastAPI 0.121.3 and the packages that it needs, each with an exact version.

* `COPY ./server.py /src/server.py`: Copy the server implementation file (`server.py`) in the build stage (in `/src/server.py`).

* `RUN set -xe; ...`: Create the app filesystem in `/rootfs`.
  `lddtree` copies the Python interpreter, the compiled Python modules and the shared libraries that they need.
  `tar` copies the Python standard library with the installed packages, the dynamic linker cache (`/etc/ld.so.cache`) and the server.
  `chroot` makes sure that the server and all the compiled Python modules load in the new filesystem.
  `lddtree` and `chroot` skip the `_tkinter` module, because the app doesn't use it and it needs large X11 and Tk libraries.

* `FROM scratch`: Build the filesystem from the [`scratch` container image](https://hub.docker.com/_/scratch/), to [create a base image](https://docs.docker.com/build/building/base-images/).

* `COPY --from=build /rootfs /`: Copy the app filesystem from the build stage.

The following options are available for customizing the app:

* If you only update the implementation in the `server.py` source file, you don't need to make any other changes.

* If you create any new source files, copy them into the app filesystem by using the `COPY` command in the `Dockerfile`.

* More extensive changes may require extending the `Dockerfile` ([see `Dockerfile` syntax reference](https://docs.docker.com/engine/reference/builder/)).

## Learn more

Use the `--help` option for detailed information on using Unikraft Cloud:

```bash title="unikraft"
unikraft --help
```

Or visit the [CLI Reference](https://unikraft.com/docs/cli/unikraft).
