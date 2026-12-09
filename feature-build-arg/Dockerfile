FROM debian:bookworm-slim

ARG MESSAGE

RUN : "${MESSAGE:?set it with --build-arg MESSAGE=<text>}"; \
    set -xe; \
    apt-get -yqq update; \
    apt-get -yqq install busybox; \
    rm -rf /var/lib/apt/lists/*; \
    mkdir /www; \
    echo "$MESSAGE" > /www/index.html

CMD ["/bin/busybox", "httpd", "-f", "-p", "8080", "-h", "/www"]
