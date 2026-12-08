# The preview stage: PAL -> PNG with Cairo (pycairo), and a side-by-side comparison with Pillow.
# Debian's packages, so nothing is compiled; to upgrade, change the Debian release.
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-cairo python3-pil python3-numpy \
 && rm -rf /var/lib/apt/lists/*
