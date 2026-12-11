#!/bin/sh

set -e

# Docker needs the cgroup v2 hierarchy.
if ! grep -q ' /sys/fs/cgroup cgroup2 ' /proc/mounts; then
    mount -t cgroup2 none /sys/fs/cgroup
fi

# The root filesystem is an overlay, which Docker can't use for its storage.
# Keep images and containers in a tmpfs instead. They use instance memory.
mkdir -p /var/lib/docker
mount -t tmpfs -o "size=${DOCKER_STORAGE_SIZE:-1G}" tmpfs /var/lib/docker

dockerd > /var/log/dockerd.log 2>&1 &

i=0
until docker info > /dev/null 2>&1; do
    i=$((i + 1))
    if [ "$i" -gt 60 ]; then
        echo "dockerd did not start:" >&2
        cat /var/log/dockerd.log >&2
        exit 1
    fi
    sleep 1
done

echo "dockerd is ready"

exec "$@"
