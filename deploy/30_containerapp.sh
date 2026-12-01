#!/usr/bin/env bash
# Log Analytics workspace, Container Apps environment, the app (consumption, min 0 / max 2, system-assigned identity,
# ACR pull by identity), Key Vault roles, Key Vault-referenced secrets and env vars. Idempotent; safe to re-run after
# new secrets appear in Key Vault (GitHub App). Needs an image in ACR first: deploy/40_build_deploy.sh.
source "$(dirname "$0")/lib.sh"; deploy_init "$@"
az extension show -n containerapp >/dev/null 2>&1 || run az extension add --name containerapp --upgrade -y
for p in Microsoft.App Microsoft.OperationalInsights; do
  [ "$(az provider show --namespace "$p" --query registrationState -o tsv)" = Registered ] || run az provider register --namespace "$p" --wait
done
say "== log analytics $AZ_LOG_WORKSPACE"
if exists az monitor log-analytics workspace show -g "$AZ_RESOURCE_GROUP" -n "$AZ_LOG_WORKSPACE" --query name; then note "workspace" exists
else run az monitor log-analytics workspace create -g "$AZ_RESOURCE_GROUP" -n "$AZ_LOG_WORKSPACE" -l "$AZ_LOCATION" --retention-time 30 -o none; fi
say "== environment $AZ_CONTAINERAPP_ENV"
if exists az containerapp env show -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_ENV" --query name; then note "environment" exists
elif [ "$CHECK" = 1 ]; then say "  (would run) az containerapp env create ..."
else
  wid="$(az monitor log-analytics workspace show -g "$AZ_RESOURCE_GROUP" -n "$AZ_LOG_WORKSPACE" --query customerId -o tsv)"
  wkey="$(az monitor log-analytics workspace get-shared-keys -g "$AZ_RESOURCE_GROUP" -n "$AZ_LOG_WORKSPACE" --query primarySharedKey -o tsv)"
  az containerapp env create -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_ENV" -l "$AZ_LOCATION" --logs-workspace-id "$wid" --logs-workspace-key "$wkey" -o none
fi
say "== app $AZ_CONTAINERAPP_NAME"
tag="$(az acr repository show-tags -n "$AZ_ACR_NAME" --repository kogaion-api --orderby time_desc --top 1 -o tsv 2>/dev/null || true)"
[ -n "$tag" ] || { echo "no kogaion-api image in $AZ_ACR_NAME yet; run deploy/40_build_deploy.sh first" >&2; [ "$CHECK" = 1 ] || exit 2; }
if exists az containerapp show -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --query name; then note "app" "exists"
else
  run az containerapp create -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --environment "$AZ_CONTAINERAPP_ENV" \
    --image "$AZ_ACR_NAME.azurecr.io/kogaion-api:$tag" --registry-server "$AZ_ACR_NAME.azurecr.io" --registry-identity system --system-assigned \
    --target-port 8080 --ingress external --min-replicas 0 --max-replicas 2 --cpu 0.5 --memory 1.0Gi -o none
fi
principal="$(az containerapp show -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --query identity.principalId -o tsv 2>/dev/null || true)"
[ -n "$principal" ] || { note "identity" "none yet (check mode)"; exit 0; }
kv_id="$(az keyvault show -n "$AZ_KEYVAULT_NAME" --query id -o tsv)"
acr_id="$(az acr show -n "$AZ_ACR_NAME" --query id -o tsv)"
for pair in "Key Vault Secrets User|$kv_id" "AcrPull|$acr_id"; do   # az containerapp create grants AcrPull itself; checked anyway
  role="${pair%%|*}"; scope="${pair#*|}"
  if exists az role assignment list --assignee "$principal" --scope "$scope" --role "$role" --query "[0].id"; then note "identity role" "$role"
  else run az role assignment create --assignee-object-id "$principal" --assignee-principal-type ServicePrincipal --scope "$scope" --role "$role" -o none; fi
done
say "== secrets as Key Vault references, env vars"
kv_uri="https://$AZ_KEYVAULT_NAME.vault.azure.net/secrets"
secrets=("pg-dsn=keyvaultref:$kv_uri/pg-dsn,identityref:system"); envs=("DATABASE_URL=secretref:pg-dsn" "GITHUB_REPO=$GITHUB_REPO")
for pair in github-app-id:GITHUB_APP_ID github-app-private-key:GITHUB_APP_PRIVATE_KEY; do
  s="${pair%%:*}"; e="${pair##*:}"
  if exists az keyvault secret show --vault-name "$AZ_KEYVAULT_NAME" -n "$s" --query id; then secrets+=("$s=keyvaultref:$kv_uri/$s,identityref:system"); envs+=("$e=secretref:$s")
  else note "$s" "not in Key Vault yet; skipped"; fi
done
if [ "$CHECK" = 1 ]; then note "secrets" "${secrets[*]}"; note "env" "${envs[*]}"; exit 0; fi
ok=0
for i in 1 2 3 4 5 6; do   # role propagation can take a minute; the reference is validated at set time
  az containerapp secret set -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --secrets "${secrets[@]}" -o none && { ok=1; break; }
  say "  secret set failed (attempt $i), waiting 20 s"; sleep 20
done
[ "$ok" = 1 ] || { echo "could not set the Key Vault references; re-run this script in a few minutes" >&2; exit 1; }
az containerapp update -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --min-replicas 0 --max-replicas 2 --set-env-vars "${envs[@]}" -o none
note "fqdn" "$(az containerapp show -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --query properties.configuration.ingress.fqdn -o tsv)"
note "scale" "$(az containerapp show -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --query '[properties.template.scale.minReplicas,properties.template.scale.maxReplicas]' -o tsv | tr '\n' ' ')"
