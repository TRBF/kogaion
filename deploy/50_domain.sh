#!/usr/bin/env bash
# Custom domain (API_DOMAIN) with a Container Apps managed certificate.
#   deploy/50_domain.sh --check            print the records, current DNS and binding; change nothing
#   deploy/50_domain.sh [--wait-minutes N]  print the two DNS records, poll DNS for up to N minutes (default 30),
#                                           and only once both resolve add the hostname to the app and bind the
#                                           managed certificate. Idempotent; re-run freely.
# Azure refuses `hostname add` until the asuid TXT record resolves, so nothing changes on the app before DNS exists.
# Exit 3 means "DNS not yet in place": create the records at the DNS host and re-run.
source "$(dirname "$0")/lib.sh"; deploy_init "$@"
WAIT_MINUTES=30
while [ $# -gt 0 ]; do
  case "$1" in
    --wait-minutes) WAIT_MINUTES="${2:?--wait-minutes needs a number}"; shift 2 ;;
    --wait-minutes=*) WAIT_MINUTES="${1#*=}"; shift ;;
    *) shift ;;
  esac
done
[[ "$WAIT_MINUTES" =~ ^[0-9]+$ ]] || { echo "--wait-minutes must be a whole number" >&2; exit 2; }
[ -n "${API_DOMAIN:-}" ] || { echo "API_DOMAIN is empty in $ENV_FILE" >&2; exit 2; }
for v in AZ_CONTAINERAPP_NAME AZ_CONTAINERAPP_ENV; do
  [ -n "${!v:-}" ] || { echo "$v is empty in $ENV_FILE" >&2; exit 2; }
done
RESOLVER="${KOGAION_DNS_RESOLVER:-1.1.1.1}"

# dns_lookup TYPE NAME: print the first record value (CNAME without trailing dot, TXT without quotes), or nothing.
# Uses dig when installed; otherwise a stdlib-only python3 UDP query to the same resolver.
dns_lookup() {
  if command -v dig >/dev/null; then
    dig +short "$1" "$2" @"$RESOLVER" | tr -d '"' | sed 's/\.$//' | head -1
    return 0
  fi
  python3 - "$1" "$2" "$RESOLVER" <<'PY' 2>/dev/null || true
import random, socket, struct, sys
qtype = {"CNAME": 5, "TXT": 16}[sys.argv[1]]
name, server = sys.argv[2].rstrip("."), sys.argv[3]
qid = random.randrange(65536)
q = struct.pack(">HHHHHH", qid, 0x0100, 1, 0, 0, 0)
q += b"".join(bytes([len(p)]) + p.encode() for p in name.split(".")) + b"\0" + struct.pack(">HH", qtype, 1)
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(5); s.sendto(q, (server, 53))
r = s.recv(4096)
if struct.unpack(">H", r[:2])[0] != qid: sys.exit(1)
an = struct.unpack(">H", r[6:8])[0]
def read_name(off):
    labels, end = [], None
    while True:
        n = r[off]
        if n == 0: off += 1; break
        if n & 0xC0 == 0xC0:
            if end is None: end = off + 2
            off = struct.unpack(">H", r[off:off + 2])[0] & 0x3FFF; continue
        labels.append(r[off + 1:off + 1 + n].decode()); off += 1 + n
    return ".".join(labels), (end if end is not None else off)
_, off = read_name(12); off += 4
for _ in range(an):
    _, off = read_name(off)
    rtype, _, _, rdlen = struct.unpack(">HHIH", r[off:off + 10]); off += 10
    rdata_off = off; off += rdlen
    if rtype != qtype: continue
    if rtype == 5:
        print(read_name(rdata_off)[0]); break
    i, parts = rdata_off, []
    while i < rdata_off + rdlen:
        n = r[i]; parts.append(r[i + 1:i + 1 + n].decode()); i += 1 + n
    print("".join(parts)); break
PY
}

app_fqdn="$(az containerapp show -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --query properties.configuration.ingress.fqdn -o tsv)"
verify_id="$(az containerapp show -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --query properties.customDomainVerificationId -o tsv)"
[ -n "$app_fqdn" ] && [ -n "$verify_id" ] || { echo "could not read the app FQDN or verification id" >&2; exit 2; }
host="${API_DOMAIN%%.*}"; zone="${API_DOMAIN#*.}"
binding() { az containerapp hostname list -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --query "[?name=='$API_DOMAIN'].bindingType" -o tsv 2>/dev/null || true; }
bound="$(binding)"

say "== records to create at the DNS host of $zone"
say "  CNAME  host: $host  value: $app_fqdn  TTL: automatic"
say "  TXT    host: asuid.$host  value: $verify_id  TTL: automatic"
cname="$(dns_lookup CNAME "$API_DOMAIN")"; txt="$(dns_lookup TXT "asuid.$API_DOMAIN")"
say "== current DNS ($RESOLVER)"; note "CNAME $API_DOMAIN" "${cname:-none}"; note "TXT asuid.$API_DOMAIN" "${txt:-none}"
note "hostname binding on the app" "${bound:-none}"
[ "$CHECK" = 1 ] && exit 0

if [ "$bound" != "SniEnabled" ]; then
  say "== waiting up to $WAIT_MINUTES min for both records at $RESOLVER"
  deadline=$(( $(date +%s) + WAIT_MINUTES * 60 ))
  while [ "$cname" != "$app_fqdn" ] || [ "$txt" != "$verify_id" ]; do
    if [ "$(date +%s)" -ge "$deadline" ]; then
      echo "DNS not yet in place (CNAME=${cname:-none}, TXT=${txt:-none}); create the two records above at the DNS host of $zone, wait for propagation, then re-run deploy/50_domain.sh" >&2
      exit 3
    fi
    sleep 30
    cname="$(dns_lookup CNAME "$API_DOMAIN")"; txt="$(dns_lookup TXT "asuid.$API_DOMAIN")"
    note "CNAME / TXT" "${cname:-none} / ${txt:-none}"
  done
  if [ -z "$bound" ]; then
    say "== adding $API_DOMAIN to $AZ_CONTAINERAPP_NAME"
    az containerapp hostname add -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --hostname "$API_DOMAIN" -o none
  fi
  say "== binding a managed certificate (can take up to 20 minutes)"
  az containerapp hostname bind -g "$AZ_RESOURCE_GROUP" -n "$AZ_CONTAINERAPP_NAME" --hostname "$API_DOMAIN" \
    --environment "$AZ_CONTAINERAPP_ENV" --validation-method CNAME -o none
fi

out=""; for _ in $(seq 1 60); do out="$(curl -fs --max-time 20 "https://$API_DOMAIN/health" || true)"; [ -n "$out" ] && break; sleep 10; done
say "health https://$API_DOMAIN/health -> ${out:-no answer}"
[[ "$out" == *'"db":"ok"'* ]] || { echo "health not ok yet; the certificate may still be issuing, re-run in a few minutes" >&2; exit 4; }
