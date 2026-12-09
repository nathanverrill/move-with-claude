# The preview stage: PAL -> PNG with libmypaint (MyPaint's brush engine) and its brush collection,
# Cairo (pycairo) for the PNG, Pillow for comparisons. Debian's packages, so nothing is compiled;
# to upgrade, change the Debian release.
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-cairo python3-pil python3-numpy \
    libmypaint-1.5-1 mypaint-brushes \
 && rm -rf /var/lib/apt/lists/*
