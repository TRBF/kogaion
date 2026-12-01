# The sandbox image (KOGAION_PODMAN_IMAGE=localhost/kogaion-sandbox:bookworm). Debian slim plus git and nothing else:
# `lake build` runs `git` on every package in /deps/packages to compare it with the pinned manifest, and fails with
# "failed to execute 'git'" without it. bash and sleep (run.sh, the fixtures) come with the base image.
# deploy/vm_worker_remote.sh builds it as the worker user: podman build -t localhost/kogaion-sandbox:bookworm -f <this> <empty dir>
FROM docker.io/library/debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
