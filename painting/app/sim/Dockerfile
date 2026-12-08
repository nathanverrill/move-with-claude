# The 3D view: MuJoCo, rendering without a screen through OSMesa (software OpenGL).
FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends libosmesa6 libgl1 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir mujoco numpy pillow
ENV MUJOCO_GL=osmesa PYOPENGL_PLATFORM=osmesa
