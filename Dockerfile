# Wisecow — cow wisdom web server (port 4499)
FROM ubuntu:22.04

RUN apt-get update && apt-get install -y --no-install-recommends \
        fortune-mod \
        cowsay \
        netcat-openbsd \
        bash \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# fortune/cowsay binaries live in /usr/games on Ubuntu
ENV PATH="/usr/games:${PATH}"

WORKDIR /app
COPY wisecow.sh /app/wisecow.sh
RUN chmod +x /app/wisecow.sh

# Run as non-root
RUN useradd -m wisecow && chown -R wisecow:wisecow /app
USER wisecow

EXPOSE 4499

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD bash -c 'exec 3<>/dev/tcp/127.0.0.1/4499' || exit 1

CMD ["/app/wisecow.sh"]
