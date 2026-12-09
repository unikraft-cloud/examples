FROM neo4j:2026.10.2-trixie

COPY neo4j.conf /var/lib/neo4j/conf/neo4j.conf

COPY entrypoint.sh /entrypoint.sh

# Clear the image entrypoint. The Kraftfile cmd sets the full command.
ENTRYPOINT []
