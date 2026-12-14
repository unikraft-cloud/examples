# SvelteKit HTTP Server

This guide explains how to create and deploy a [SvelteKit](https://kit.svelte.dev/) app.
[SvelteKit](https://kit.svelte.dev/) builds on Svelte, a UI framework that uses a compiler to let you write breathtakingly concise components that do minimal work in the browser.

To run this example, follow these steps:

1. Install the [unikraft CLI](https://unikraft.com/docs/cli).
   You need a [BuildKit](https://github.com/moby/buildkit) builder. The easiest way to get one is via [Docker](https://docs.docker.com/engine/install/).
   Alternatively, you can also directly set up and use BuildKit, see the [quick start](https://github.com/moby/buildkit#quick-start).
   `unikraft build` builds the image for every architecture in the `Kraftfile`.
   An architecture other than the one of your machine needs [QEMU](https://docs.docker.com/build/building/multi-platform/#qemu), or pass `--arch x86_64` to build for `x86_64` only.

2. Clone the [`examples` repository](https://github.com/unikraft-cloud/examples) and `cd` into the `examples/httpserver-node22-sveltekit/` directory:

   ```bash
   git clone https://github.com/unikraft-cloud/examples
   cd examples/httpserver-node22-sveltekit/
   ```

Make sure to log into Unikraft Cloud and pick a [metro](https://unikraft.com/docs/platform/metros) close to you.
This guide uses `fra` (Frankfurt, 🇩🇪):

```bash title="unikraft"
unikraft login
```

When done, invoke the following command to deploy this app on Unikraft Cloud:

```bash title="unikraft"
unikraft build . --output <my-org>/httpserver-node22-sveltekit:latest
unikraft run --metro fra \
  -m 512M \
  -p 443:3000/tls+http \
  --scale-to-zero policy=on,cooldown-time=1000 \
  --image <my-org>/httpserver-node22-sveltekit:latest
```

The output shows the instance address and other details:

```ansi title="unikraft"
metro:        fra
name:         httpserver-node22-sveltekit-zmt39
uuid:         cd5071b0-5605-4771-b75d-4789393e60de
state:        starting
image:        <my-org>/httpserver-node22-sveltekit
resources:
  memory:     512MiB
  vcpus:      1
service:
  uuid:       2cd097b5-795c-7184-2968-1508c630fb2b
  name:       dark-fog-z18n0ej1
  domains:
  - fqdn:     dark-fog-z18n0ej1.fra.unikraft.app
networks:
- uuid:       e715723d-4659-2006-bd7b-68a5a3c33cce
  private-ip: 10.0.3.3
  mac:        12:b0:a0:31:90:5a
timestamps:
  created:    just now
```

In this case, the instance name is `httpserver-node22-sveltekit-zmt39` and the address is `https://dark-fog-z18n0ej1.fra.unikraft.app`.
They're different for each run.

Use `curl` to query the Unikraft Cloud instance:

```bash
curl https://dark-fog-z18n0ej1.fra.unikraft.app
```

```text
<!doctype html>
<html lang="en">
[...]
        <body data-sveltekit-preload-data="hover">
[...]
```

Or even better, point a browser at it 😀
This will get you to play with the SvelteKit demo app.

You can list information about the instance by running:

```bash title="unikraft"
unikraft instances list
```

```ansi title="unikraft"
METRO  NAME                               STATE    IMAGE                                 ARGS  MEMORY  VCPUS  FQDN                                CREATED
fra    httpserver-node22-sveltekit-zmt39  running  <my-org>/httpserver-node22-sveltekit        512MiB  1      dark-fog-z18n0ej1.fra.unikraft.app  2 minutes ago
```

When done, you can remove the instance:

```bash title="unikraft"
unikraft instances delete httpserver-node22-sveltekit-zmt39
```

## Customize your app

To customize the app, update the files in the repository.
That is, you update the SvelteKit / Node / `npm`-specific files, or the Unikraft Cloud-specific files.
This section details each below.

### Updating the app

Updating the SvelteKit app is reliant on making `npm`-related updates.

[`npm`](https://www.npmjs.com/) is a package manager for Node.
It's used to install dependencies for Node apps.
`npm` uses a `package.json` file to list required dependencies (with versions).

[`npm create svelte@latest`](https://kit.svelte.dev/docs/creating-a-project) generated the app files, using the [`@sveltejs/adapter-node`](https://kit.svelte.dev/docs/adapter-node) adapter.

The `src/routes/sverdle/` directory contains the core implementation.
Detailed information on updating the implementation is part of the [official SvelteKit documentation](https://kit.svelte.dev/docs/introduction).

Updates to the implementation will probably require updates to the `package.json` file.
The `package.json` file lists [`npm` app dependencies](https://docs.npmjs.com/cli/v8/configuring-npm/package-json#dependencies).

#### Deploying locally

Before deploying the SvelteKit app on Unikraft Cloud, you can deploy locally.
Assuming `npm` is installed, use the following commands:

```bash
npm install
npm run dev
```

```text
  VITE v5.2.6  ready in 807 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

You can test the app locally by pointing your browser to `http://localhost:5173/`.

### Sample specification

Lines in the `Kraftfile` have the following roles:

* `spec: v0.7`: The current `Kraftfile` specification version is `0.7`.

* `targets`: Build the app for the `kraftcloud/x86_64` and `kraftcloud/arm64` targets.

* `rootfs`: Build the app root filesystem.
  `source: ./Dockerfile` means the filesystem is built using the `Dockerfile`.
  `format: erofs` means the filesystem type is [EROFS](https://erofs.docs.kernel.org/).

* `cmd: ["/usr/local/bin/node", "/app/build/index.js"]`: Use `/usr/local/bin/node /app/build/index.js` as the starting command of the instance.

Lines in the `Dockerfile` have the following roles:

* `FROM --platform=$BUILDPLATFORM node:22-alpine3.24 AS build`: Use the base image of the `node:22-alpine3.24` container.
  This provides the `npm` binary and other Node-related components.
  The build output is JavaScript, so this stage runs on the architecture of the build machine.
  Name the current image `build`.

* `WORKDIR /app`: Use `/app` as working directory.
  All other commands in the `Dockerfile` run inside this directory.

* `COPY package.json package-lock.json .npmrc /app/`: Copy the `npm` configuration files to be able to install dependencies.

* `RUN npm ci`: Install the `npm` components at the versions listed in `package-lock.json`.

* `COPY . /app`: Copy contents of the current directory (the actual app files) in the Docker filesystem.
  Note that paths in the `.dockerignore` file aren't copied.

* `RUN npm run build`: Build the files required for running the app standalone.
  The app entry point is the resulting `/app/build/index.js` file that's used as the start command in the `Kraftfile`.

* `RUN <<EOF ...`: Configure the app as a module.

* `FROM node:22-alpine3.24 AS rootfs`: Prepare the app filesystem with the Node.js image of the target architecture.

* `RUN apk add --no-cache lddtree pax-utils`: Install `lddtree`, which finds the libraries that a binary needs.

* `RUN npm ci --omit=dev`: Install the runtime dependencies for the target architecture.

* `COPY --from=build /app/build /app/build`: Copy the app build directory from the `build` image.

* `RUN ...`: Copy the `node` binary, the libraries that it needs, and `/app` to `/rootfs`.
  Then make sure that `node` starts in `/rootfs`.

* `FROM scratch`: Use [the `scratch` empty filesystem](https://hub.docker.com/_/scratch/) as the actual runtime environment.
  It will only contain the required files from the build.

* `COPY --from=rootfs /rootfs /`: Copy the prepared files to the `scratch`-based image.

#### Customization options

It's unlikely you will have to update the `Kraftfile`.
The only potential update is the `cmd` option.
But since SvelteKit / `npm` generates the `/app/build/index.js` file, you're unlikely to update it.

You also don't need to change the `Dockerfile`.
Updates to the app would be part of the `package.json` file or the `src/` directory.
And updating these won't affect the contents of the `Dockerfile`.
Still, if required, apps may require extending the `Dockerfile` with extra [`Dockerfile` commands](https://docs.docker.com/engine/reference/builder/).

## Learn more

Use the `--help` option for detailed information on using Unikraft Cloud:

```bash title="unikraft"
unikraft --help
```

Or visit the [CLI Reference](https://unikraft.com/docs/cli/unikraft).
