FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends fontconfig && rm -rf /var/lib/apt/lists/*
# Place licensed fonts and their license in the build context before building.
COPY fonts/ /usr/local/share/fonts/cryopg/
RUN fc-cache -f
CMD ["fc-list"]
