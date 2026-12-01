#!/usr/bin/env bash
# Prints the state of every prerequisite. Changes nothing; --check is implied.
source "$(dirname "$0")/lib.sh"; deploy_init "$@" --check
say "== account"
note "subscription" "$(az account show --query name -o tsv)"
note "az version" "$(az version --query '"azure-cli"' -o tsv)"
say "== resource group $AZ_RESOURCE_GROUP"
if exists az group show -n "$AZ_RESOURCE_GROUP" --query name; then
  note "exists in" "$(az group show -n "$AZ_RESOURCE_GROUP" --query location -o tsv)"
else note "state" "MISSING (az group create -n $AZ_RESOURCE_GROUP -l $AZ_LOCATION)"; fi
say "== extensions"
for e in containerapp; do
  if az extension show -n "$e" >/dev/null 2>&1; then note "$e" "installed $(az extension show -n "$e" --query version -o tsv)"
  elif [ -n "$(az extension list-available --query "[?name=='$e'].name" -o tsv)" ]; then note "$e" "available (az extension add --name $e)"
  else note "$e" "NOT IN THE EXTENSION INDEX"; fi
done
say "== providers"
for p in Microsoft.App Microsoft.ContainerRegistry Microsoft.KeyVault Microsoft.OperationalInsights Microsoft.DBforPostgreSQL; do
  note "$p" "$(az provider show --namespace "$p" --query registrationState -o tsv 2>&1 | head -1)"
done
say "== postgres flexible server in $AZ_LOCATION"
if az postgres flexible-server list-skus -l "$AZ_LOCATION" --query "[].supportedServerEditions[?name=='Burstable'][].supportedServerSkus[].name" -o tsv 2>/dev/null | grep -qx Standard_B1ms; then
  note "Standard_B1ms (Burstable)" "offered"
else note "Standard_B1ms (Burstable)" "NOT OFFERED in $AZ_LOCATION"; fi
if [ -n "${AZ_PG_SERVER:-}" ] && exists az postgres flexible-server show -g "$AZ_RESOURCE_GROUP" -n "$AZ_PG_SERVER" --query name; then
  note "server $AZ_PG_SERVER" "$(az postgres flexible-server show -g "$AZ_RESOURCE_GROUP" -n "$AZ_PG_SERVER" --query '[state,version,sku.name]' -o tsv | tr '\t\n' '  ')"
else note "server ${AZ_PG_SERVER:-<unset>}" "not created yet (deploy/10_postgres.sh)"; fi
say "== name availability"
if [ -n "${AZ_ACR_NAME:-}" ]; then
  if [ "$(az acr check-name -n "$AZ_ACR_NAME" --query nameAvailable -o tsv)" = "true" ]; then
    note "acr $AZ_ACR_NAME" "available"
  else note "acr $AZ_ACR_NAME" "TAKEN ($(az acr check-name -n "$AZ_ACR_NAME" --query message -o tsv))"; fi
else note "acr" "AZ_ACR_NAME unset"; fi
if [ -n "${AZ_KEYVAULT_NAME:-}" ]; then
  if az keyvault show -n "$AZ_KEYVAULT_NAME" -g "$AZ_RESOURCE_GROUP" --query name -o tsv 2>/dev/null | grep -q .; then
    note "key vault" "exists (ours)"
  elif python3 -c "import socket,sys; socket.gethostbyname(sys.argv[1])" "$AZ_KEYVAULT_NAME.vault.azure.net" >/dev/null 2>&1; then
    note "key vault name" "TAKEN or yours ($AZ_KEYVAULT_NAME.vault.azure.net resolves)"
  else note "key vault name" "available (no DNS record)"; fi
else note "keyvault" "AZ_KEYVAULT_NAME unset"; fi
say "== vm $VM_NAME"
if exists az vm show -g "$AZ_RESOURCE_GROUP" -n "$VM_NAME" --query name; then
  note "power" "$(az vm get-instance-view -g "$AZ_RESOURCE_GROUP" -n "$VM_NAME" --query "instanceView.statuses[?starts_with(code,'PowerState')].displayStatus" -o tsv)"
  note "public ip" "$(az vm show -d -g "$AZ_RESOURCE_GROUP" -n "$VM_NAME" --query publicIps -o tsv)"
else note "state" "MISSING"; fi
say "== local tools"
for t in gh jq openssl psql ssh scp dig curl git; do note "$t" "$(command -v "$t" || echo MISSING)"; done
