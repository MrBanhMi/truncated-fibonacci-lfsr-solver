FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libc6-dev \
    socat \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 ctf
WORKDIR /home/ctf

COPY src.c ./src.c
COPY data ./data
COPY flag ./flag

RUN gcc -O2 -fno-stack-protector -no-pie -o chall src.c \
    && chmod 555 chall \
    && chmod 444 src.c data flag

USER ctf
EXPOSE 31337

CMD ["socat", "TCP-LISTEN:31337,reuseaddr,fork", "EXEC:/home/ctf/chall,stderr"]
