#!/usr/bin/env bash
# Build api/Dockerfile in the cloud (az acr build with the repo root as context; .dockerignore keeps it to api/)
# and roll the Container App to it. Nothing is built on this machine. Idempotent per git sha. The revision suffix
# r<tag>-<HHMMSS> is unique per deploy, so IMAGE_TAG=<old sha> rolls back even when that tag had a revision before.
source "$(dirname "$0")/lib.sh"; deploy_init "$@"
tag="${IMAGE_TAG:-$(git -C "$REPO_ROOT" rev-parse --short HEAD)}"
image="$AZ_ACR_NAME.azurecr.io/kogaion-api:$tag"
current="$(az containerapp show -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --query 'properties.template.containers[0].image' -o tsv 2>/dev/null || echo none)"
built="$(az acr repository show-tags -n "$AZ_ACR_NAME" --repository kogaion-api -o tsv 2>/dev/null | grep -cx "$tag" || true)"
note "target image" "$image"; note "already built" "$([ "$built" = 1 ] && echo yes || echo no)"; note "running image" "$current"
[ "$CHECK" = 1 ] && exit 0
[ "$built" = 1 ] || (cd "$REPO_ROOT" && az acr build --registry "$AZ_ACR_NAME" --image "kogaion-api:$tag" --file api/Dockerfile .)
if [ "$current" = none ]; then say "image built; the app does not exist yet: run deploy/30_containerapp.sh"; exit 0; fi
[ "$current" = "$image" ] || az containerapp update -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --image "$image" --revision-suffix "r$tag-$(date -u +%H%M%S)" --query properties.latestRevisionName -o tsv
fqdn="$(az containerapp show -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --query properties.configuration.ingress.fqdn -o tsv)"
out=""; for i in $(seq 1 36); do out="$(curl -fs --max-time 20 "https://$fqdn/health" || true)"; [ -n "$out" ] && break; sleep 5; done
say "health https://$fqdn/health -> $out"
[[ "$out" == *'"db":"ok"'* ]]
