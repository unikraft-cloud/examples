FROM busybox:1.37-musl

ARG MESSAGE

RUN : "${MESSAGE:?set it with --build-arg MESSAGE=<text>}"; \
    mkdir /www; \
    echo "$MESSAGE" > /www/index.html

CMD ["/bin/busybox", "httpd", "-f", "-p", "8080", "-h", "/www"]
