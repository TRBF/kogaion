#!/usr/bin/env bash
# Azure Database for PostgreSQL Flexible Server: the reference instance's database (any PostgreSQL 16 works; docs/SELF-HOSTING.md).
# PostgreSQL 16, Burstable Standard_B1ms, 32 GB, 7-day backups, no HA, no zone redundancy, no geo backup; public access limited to
# the "allow Azure services" rule (0.0.0.0) plus this machine's current public IP; TLS required; password auth only.
# The admin password is generated once (openssl rand -base64 32) and goes straight into Key Vault as pg-admin-password through
# deploy/70_secrets.sh on stdin; the DSN is assembled in memory and stored as pg-dsn. Nothing secret is printed or written to disk.
# Needs the Key Vault from deploy/20_keyvault_acr.sh. Idempotent; --check prints state only.
#   deploy/10_postgres.sh [--check]
#   deploy/10_postgres.sh --rotate-password     # new admin password: Key Vault first, then the server, then pg-dsn
source "$(dirname "$0")/lib.sh"; deploy_init "$@"
ROTATE=0; for a in "$@"; do [ "$a" = "--rotate-password" ] && ROTATE=1; done
: "${AZ_PG_SERVER:?set AZ_PG_SERVER in deploy/azure.env}" "${AZ_PG_ADMIN:?set AZ_PG_ADMIN in deploy/azure.env}" "${AZ_KEYVAULT_NAME:?set AZ_KEYVAULT_NAME in deploy/azure.env}"
RG=(-g "$AZ_RESOURCE_GROUP")
host="$AZ_PG_SERVER.postgres.database.azure.com"
secret() { az keyvault secret show --vault-name "$AZ_KEYVAULT_NAME" -n "$1" --query value -o tsv 2>/dev/null || true; }
store()  { "$REPO_ROOT/deploy/70_secrets.sh" "$1"; }   # value on stdin only
exists az keyvault show -n "$AZ_KEYVAULT_NAME" --query name || { echo "Key Vault $AZ_KEYVAULT_NAME not found; run deploy/20_keyvault_acr.sh first" >&2; exit 2; }

say "== resource provider Microsoft.DBforPostgreSQL"
st="$(az provider show --namespace Microsoft.DBforPostgreSQL --query registrationState -o tsv)"
note "registrationState" "$st"
[ "$st" = Registered ] || run az provider register --namespace Microsoft.DBforPostgreSQL --wait

say "== sku Standard_B1ms (Burstable) in $AZ_LOCATION"
if az postgres flexible-server list-skus -l "$AZ_LOCATION" --query "[].supportedServerEditions[?name=='Burstable'][].supportedServerSkus[].name" -o tsv 2>/dev/null | grep -qx Standard_B1ms; then
  note "Standard_B1ms" "offered"
else
  echo "Standard_B1ms (Burstable) is not offered in $AZ_LOCATION" >&2; exit 3
fi

server_exists=0
exists az postgres flexible-server show "${RG[@]}" -n "$AZ_PG_SERVER" --query name && server_exists=1

say "== admin password (Key Vault secret pg-admin-password)"
pw="$(secret pg-admin-password)"
have_pw=0; [ -z "$pw" ] || have_pw=1
if [ "$have_pw" = 1 ] && [ "$ROTATE" = 0 ]; then
  note "pg-admin-password" "in Key Vault"
elif [ "$CHECK" = 1 ]; then
  note "pg-admin-password" "$([ "$have_pw" = 1 ] && printf 'in Key Vault (would rotate)' || printf 'missing (would generate)')"
elif [ "$server_exists" = 1 ] && [ "$ROTATE" = 0 ]; then
  echo "server $AZ_PG_SERVER exists but pg-admin-password is not in Key Vault; run: deploy/10_postgres.sh --rotate-password" >&2; exit 2
else
  # 44 base64 characters: always one '=' plus upper, lower and digits, so Azure's 3-of-4 complexity rule holds.
  pw="$(openssl rand -base64 32)"
  printf '%s' "$pw" | store pg-admin-password >/dev/null
  note "pg-admin-password" "generated and stored in Key Vault"
fi

say "== server $AZ_PG_SERVER"
if [ "$server_exists" = 1 ]; then
  note "server" "$(az postgres flexible-server show "${RG[@]}" -n "$AZ_PG_SERVER" --query '[state,version,sku.name,storage.storageSizeGb,backup.backupRetentionDays,highAvailability.mode,network.publicNetworkAccess]' -o tsv | tr '\t\n' '  ')"
  if [ "$ROTATE" = 1 ] && [ "$CHECK" = 0 ]; then
    az postgres flexible-server update "${RG[@]}" -n "$AZ_PG_SERVER" --admin-password "$pw" -o none
    note "admin password" "rotated on the server"
  fi
elif [ "$CHECK" = 1 ]; then
  say "  (would run) az postgres flexible-server create -g $AZ_RESOURCE_GROUP -n $AZ_PG_SERVER -l $AZ_LOCATION --version 16 --tier Burstable --sku-name Standard_B1ms --storage-size 32 --backup-retention 7 --zonal-resiliency Disabled --geo-redundant-backup Disabled --public-access Enabled --admin-user $AZ_PG_ADMIN --admin-password <from Key Vault>"
  say "  (would then) TLS on, azure.extensions, firewall rules, databases kogaion and kogaion_ci, pg-dsn"
  exit 0
else
  # The password is on az's argv for the length of this call (az has no stdin form); it is never echoed, and -o none
  # keeps the create result (which can include a connection string) off the terminal.
  az postgres flexible-server create "${RG[@]}" -n "$AZ_PG_SERVER" -l "$AZ_LOCATION" \
    --version 16 --tier Burstable --sku-name Standard_B1ms --storage-size 32 --storage-auto-grow Disabled \
    --backup-retention 7 --geo-redundant-backup Disabled --zonal-resiliency Disabled \
    --public-access Enabled --password-auth Enabled --microsoft-entra-auth Disabled \
    --admin-user "$AZ_PG_ADMIN" --admin-password "$pw" --yes -o none
  note "server" "created"
fi

say "== TLS"
tls="$(az postgres flexible-server parameter show "${RG[@]}" -s "$AZ_PG_SERVER" -n require_secure_transport --query value -o tsv)"
note "require_secure_transport" "$tls"
[ "${tls,,}" = on ] || run az postgres flexible-server parameter set "${RG[@]}" -s "$AZ_PG_SERVER" -n require_secure_transport --value on -o none

say "== extension allow-list (azure.extensions)"
cur="$(az postgres flexible-server parameter show "${RG[@]}" -s "$AZ_PG_SERVER" -n azure.extensions --query value -o tsv)"
allowed="$(az postgres flexible-server parameter show "${RG[@]}" -s "$AZ_PG_SERVER" -n azure.extensions --query allowedValues -o tsv)"
want="$cur"
for e in pg_trgm pgcrypto; do
  # use the spelling Azure lists in allowedValues (matched case-insensitively); keep whatever is already allowed
  spelled="$(tr ',' '\n' <<<"$allowed" | tr -d ' ' | grep -ix "$e" | head -1 || true)"
  [ -n "$spelled" ] || { echo "$e is not in azure.extensions allowedValues on $AZ_PG_SERVER" >&2; exit 3; }
  tr ',' '\n' <<<"$cur" | tr -d ' ' | grep -qix "$e" || want="${want:+$want,}$spelled"
done
note "azure.extensions" "${cur:-<empty>}"
[ "$want" = "$cur" ] || run az postgres flexible-server parameter set "${RG[@]}" -s "$AZ_PG_SERVER" -n azure.extensions --value "$want" -o none

say "== public network access"
# az 2.90 turns "create --public-access None" into publicNetworkAccess=Disabled, and firewall rules then fail; the
# firewall below is the only gate, so public access must be Enabled (with no rule beyond the two below).
pna="$(az postgres flexible-server show "${RG[@]}" -n "$AZ_PG_SERVER" --query network.publicNetworkAccess -o tsv)"
note "publicNetworkAccess" "$pna"
[ "$pna" = Enabled ] || run az postgres flexible-server update "${RG[@]}" -n "$AZ_PG_SERVER" --public-access Enabled -o none

say "== firewall"
fw() {  # fw RULE IP: one single-address rule, created or moved to IP
  local at; at="$(az postgres flexible-server firewall-rule show "${RG[@]}" -s "$AZ_PG_SERVER" -n "$1" --query startIpAddress -o tsv 2>/dev/null || true)"
  if [ "$at" = "$2" ]; then note "$1" "$2"
  elif [ -z "$at" ]; then run az postgres flexible-server firewall-rule create "${RG[@]}" -s "$AZ_PG_SERVER" -n "$1" --start-ip-address "$2" --end-ip-address "$2" -o none
  else run az postgres flexible-server firewall-rule update "${RG[@]}" -s "$AZ_PG_SERVER" -n "$1" --start-ip-address "$2" --end-ip-address "$2" -o none; fi
}
fw AllowAllAzureServicesAndResourcesWithinAzureIps 0.0.0.0
ip="$(curl -s --max-time 10 https://api.ipify.org || true)"
[[ "$ip" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "could not read this machine's public IPv4 from api.ipify.org" >&2; exit 2; }
fw operator "$ip"

say "== databases"
for d in kogaion kogaion_ci; do
  if exists az postgres flexible-server db show "${RG[@]}" -s "$AZ_PG_SERVER" -n "$d" --query name; then note "$d" "exists"
  else run az postgres flexible-server db create "${RG[@]}" -s "$AZ_PG_SERVER" -n "$d" -o none; fi
done

say "== DSN (Key Vault secret pg-dsn)"
if [ "$CHECK" = 1 ]; then
  note "pg-dsn" "$([ -n "$(secret pg-dsn)" ] && printf 'in Key Vault' || printf 'missing (would store)')"
  exit 0
fi
enc="$(printf '%s' "$pw" | python3 -c 'import sys, urllib.parse; sys.stdout.write(urllib.parse.quote(sys.stdin.read(), safe=""))')"
dsn="postgresql://$AZ_PG_ADMIN:$enc@$host:5432/kogaion?sslmode=require"
stored="$(secret pg-dsn)"
if [ "$stored" = "$dsn" ]; then
  note "pg-dsn" "in Key Vault, current"
else
  printf '%s' "$dsn" | store pg-dsn >/dev/null
  note "pg-dsn" "stored in Key Vault"
fi
note "endpoint" "$host:5432, databases kogaion and kogaion_ci, sslmode=require"
