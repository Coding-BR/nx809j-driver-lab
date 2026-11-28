FROM node:24.22.1-bookworm-slim@sha256:be8204d4bd327363357f532187b752ff62759c31bedf98e9e18fc08c9cbd605c

ARG JDK_URL=https://github.com/adoptium/temurin25-binaries/releases/download/jdk-25.0.5.1%2B2/OpenJDK25U-jdk_x64_linux_hotspot_25.0.5.1_2.tar.gz
ARG JDK_SHA256=760f91b22c3efc9bd1b64ff950598231be82928cc807e30691a0e7a2995a62c0
ARG GHIDRA_URL=https://github.com/NationalSecurityAgency/ghidra/releases/download/Ghidra_12.2_build/ghidra_12.2_PUBLIC_20261016.zip
ARG GHIDRA_SHA256=2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl unzip libfontconfig1 libfreetype6 libxrender1 libxtst6 \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /opt/jdk /opt/ghidra \
    && curl --fail --location --retry 3 "$JDK_URL" --output /tmp/temurin.tar.gz \
    && echo "$JDK_SHA256  /tmp/temurin.tar.gz" | sha256sum --check --status \
    && tar -xzf /tmp/temurin.tar.gz --strip-components=1 -C /opt/jdk \
    && curl --fail --location --retry 3 "$GHIDRA_URL" --output /tmp/ghidra.zip \
    && echo "$GHIDRA_SHA256  /tmp/ghidra.zip" | sha256sum --check --status \
    && unzip -q /tmp/ghidra.zip -d /opt \
    && mv /opt/ghidra_12.2_PUBLIC/* /opt/ghidra/ \
    && rmdir /opt/ghidra_12.2_PUBLIC \
    && rm -f /tmp/temurin.tar.gz /tmp/ghidra.zip \
    && chown -R node:node /opt/jdk /opt/ghidra

RUN apt-get update \
    && apt-get install -y --no-install-recommends procps \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/rea
COPY tools/rea/package.json tools/rea/package-lock.json ./
RUN npm ci --omit=optional && chown -R node:node /opt/rea

ENV JAVA_HOME=/opt/jdk \
    GHIDRA_INSTALL_DIR=/opt/ghidra \
    PATH=/opt/jdk/bin:/usr/local/bin:/usr/bin:/bin \
    HOME=/home/node

USER node
WORKDIR /workspace/runs
ENTRYPOINT ["/opt/rea/node_modules/.bin/rea"]
CMD ["doctor", "--provider", "ghidra", "--json"]
