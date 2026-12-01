# The sandbox image (KOGAION_PODMAN_IMAGE=localhost/kogaion-sandbox:bookworm). Debian slim plus git and nothing else:
# `lake build` runs `git` on every package in /deps/packages to compare it with the pinned manifest, and fails with
# "failed to execute 'git'" without it. bash and sleep (run.sh, the fixtures) come with the base image.
# deploy/vm_worker_remote.sh builds it as the worker user: podman build -t localhost/kogaion-sandbox:bookworm -f <this> <empty dir>
# Pinned by digest (the multi-arch index digest of bookworm-slim, 2026-11-23 build; the same digest the VM had pulled).
# To bump: `podman pull docker.io/library/debian:bookworm-slim` then `podman image inspect debian:bookworm-slim
# --format '{{.Digest}}'` on the VM (or the registry's docker-content-digest header), replace the digest below, re-run
# deploy/60_vm_worker.sh, and re-run the fixtures (python3 -m worker.run_fixtures) before trusting the new image.
FROM docker.io/library/debian:bookworm-slim@sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
