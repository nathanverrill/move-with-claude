# Tabletop: a Franka Panda at a table of blocks, in MuJoCo. One image. MuJoCo, mink and the Panda from
# MuJoCo Menagerie, pinned here for this part alone; OSMesa so MuJoCo can render pictures without a screen.
FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends libosmesa6 git ca-certificates \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir numpy==2.3.4 pillow==12.0.0 pyopengl==3.1.9 mujoco==4.1.0 mink==1.4.0
ARG MENAGERIE_COMMIT=526cc497b73413ecd990200b926be9357c6e6b26
RUN git clone --filter=blob:none --sparse https://github.com/google-deepmind/mujoco_menagerie /menagerie \
 && cd /menagerie && git sparse-checkout set franka_emika_panda && git checkout -q $MENAGERIE_COMMIT && rm -rf .git
ENV MENAGERIE=/menagerie MUJOCO_GL=osmesa PYOPENGL_PLATFORM=osmesa
WORKDIR /work
