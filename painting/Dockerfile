# Painting: one image for all of it. svgelements and Shapely to expand a sketch; MyPaint's brush engine
# and brushes (Debian) for the preview;
# MuJoCo, mink and Rerun with the Franka Panda from MuJoCo Menagerie for the robot. Pinned; to upgrade,
# change a version or the commit.
FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends libmypaint-1.5-1 mypaint-brushes git ca-certificates \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir numpy==2.3.4 pillow==12.0.0 jsonschema==4.25.1 svgelements==1.9.6 shapely==2.1.2 mujoco==4.1.0 mink==1.4.0 rerun-sdk==0.45.0
RUN rerun analytics disable   # no usage data sent to Rerun
ARG MENAGERIE_COMMIT=526cc497b73413ecd990200b926be9357c6e6b26
RUN git clone --filter=blob:none --sparse https://github.com/google-deepmind/mujoco_menagerie /menagerie \
 && cd /menagerie && git sparse-checkout set franka_emika_panda && git checkout -q $MENAGERIE_COMMIT && rm -rf .git
ENV MENAGERIE=/menagerie MENAGERIE_COMMIT=$MENAGERIE_COMMIT
WORKDIR /work
