# Open-source tools only: usd2gltf (OpenUSD) reads USDZ, trimesh reads GLB/glTF/OBJ/PLY/STL,
# obj2mjcf writes the MuJoCo model (CoACD splits it into convex parts for collisions),
# MuJoCo Studio (in mujoco) views it, mink solves inverse kinematics, and the Franka Panda
# comes from MuJoCo Menagerie.
FROM python:3.14-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir mujoco==4.1.0 trimesh==5.2.2 pillow==13.0.0 obj2mjcf==0.0.25 usd2gltf==0.3.5 coacd==1.0.14 mink==1.4.0
RUN git clone --filter=blob:none --sparse https://github.com/google-deepmind/mujoco_menagerie /menagerie \
 && git -C /menagerie sparse-checkout set franka_emika_panda \
 && git -C /menagerie checkout 526cc497b73413ecd990200b926be9357c6e6b26
