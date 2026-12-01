#!/usr/bin/env bash
# Key Vault (RBAC authorization) + Container Registry (Basic). Idempotent; --check prints state only.
source "$(dirname "$0")/lib.sh"; deploy_init "$@"
for p in Microsoft.KeyVault Microsoft.ContainerRegistry; do
  [ "$(az provider show --namespace "$p" --query registrationState -o tsv)" = Registered ] || run az provider register --namespace "$p" --wait
done
say "== key vault $AZ_KEYVAULT_NAME"
if exists az keyvault show -n "$AZ_KEYVAULT_NAME" -g "$AZ_RESOURCE_GROUP" --query name; then note "vault" "exists"
else run az keyvault create -n "$AZ_KEYVAULT_NAME" -g "$AZ_RESOURCE_GROUP" -l "$AZ_LOCATION" --sku standard --enable-rbac-authorization true; fi
kv_id="$(az keyvault show -n "$AZ_KEYVAULT_NAME" -g "$AZ_RESOURCE_GROUP" --query id -o tsv 2>/dev/null || true)"
me="$(az ad signed-in-user show --query id -o tsv)"
if [ -n "$kv_id" ]; then
  if exists az role assignment list --assignee "$me" --scope "$kv_id" --role "Key Vault Secrets Officer" --query "[0].id"; then note "operator role" "Key Vault Secrets Officer"
  else run az role assignment create --assignee "$me" --scope "$kv_id" --role "Key Vault Secrets Officer"; fi
fi
say "== container registry $AZ_ACR_NAME"
if exists az acr show -n "$AZ_ACR_NAME" -g "$AZ_RESOURCE_GROUP" --query name; then note "registry" "exists, sku $(az acr show -n "$AZ_ACR_NAME" --query sku.name -o tsv)"
else run az acr create -n "$AZ_ACR_NAME" -g "$AZ_RESOURCE_GROUP" -l "$AZ_LOCATION" --sku Basic --admin-enabled false; fi  # no admin user: the app pulls with its managed identity
note "login server" "$AZ_ACR_NAME.azurecr.io"
