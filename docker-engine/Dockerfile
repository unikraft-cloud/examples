FROM debian:bookworm-slim

RUN set -xe; \
    apt-get -yqq update; \
    apt-get -yqq install --no-install-recommends \
      ca-certificates \
      curl \
      gnupg \
      iptables \
      ; \
    install -m 0755 -d /etc/apt/keyrings; \
    curl -fsSL https://download.docker.com/linux/debian/gpg \
      -o /etc/apt/keyrings/docker.asc; \
    echo "deb [signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian bookworm stable" \
      > /etc/apt/sources.list.d/docker.list; \
    apt-get -yqq update; \
    apt-get -yqq install --no-install-recommends \
      containerd.io \
      docker-buildx-plugin \
      docker-ce \
      docker-ce-cli \
      docker-compose-plugin \
      ; \
    rm -rf /var/lib/apt/lists/*

# The guest kernel has no nftables, so use the legacy iptables backend.
RUN update-alternatives --set iptables /usr/sbin/iptables-legacy; \
    update-alternatives --set ip6tables /usr/sbin/ip6tables-legacy

COPY ./daemon.json /etc/docker/daemon.json
COPY ./wrapper.sh /usr/bin/wrapper.sh
