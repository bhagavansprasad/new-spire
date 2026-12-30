#!/usr/bin/env bash
# Run any SQL against Oracle Fusion via the BI Publisher SQL_Runner report.
#
# Usage: ./runsql.sh "SELECT SEGMENT1 FROM PO_HEADERS_ALL WHERE PO_HEADER_ID = 2144"
#        ./runsql.sh -f query.sql                 (read SQL from a file)
#        ./runsql.sh -p default_dev "SELECT ..."  (pick a persona explicitly)
#
# The report's data model executes the statement through
#   SELECT DBMS_XMLGEN.GETXML(:P_SQL) AS XMLDATA FROM DUAL
# so any single statement is accepted and Oracle's own <ROWSET> XML is
# returned as one CLOB column. This script unwraps that column and renders
# it. Failures (SOAP fault, HTTP error, ORA-*) exit non-zero with the text.
#
# ── Configuration (nothing about the pod is hardcoded here) ─────────
#
# Host, user and password are read TOGETHER from one source, never mixed.
# Mixing them is a real failure this script used to have: the host default
# pointed at one pod while IKS_FUSION_* in the shell named another, so the
# call went to pod A carrying pod B's credentials and BI Publisher answered
# only "invalid username or password" — with no hint that the host was the
# wrong one. One source, one triple, and every failure message now names
# the host it used and where the credentials came from.
#
# Resolution order for the host/user/password triple:
#   1. environment  — IKS_FUSION_BASE_URL + IKS_FUSION_USERNAME +
#                     IKS_FUSION_PASSWORD, all three set (what .bashrc exports)
#   2. personas.yaml — persona named by SPIRE_PERSONA (default: default_dev)
#
# Optional overrides:
#   FUSION_HOST    host only (warns when it disagrees with the credential source)
#   REPORT_PATH    BI Publisher report path
#   BIP_SERVICE    SOAP service name
#   SPIRE_PYTHON   interpreter used to read personas.yaml
#   SPIRE_SQL_VERBOSE=1  print which source was used
#   FORMAT=table (default) | csv | xml ;  RAW=1 for full BI Publisher output
#
# A persona may carry an optional sql_runner block; absent, the documented
# path is used:
#   sql_runner:
#     report_path: /Custom/bhagavan/SQL_Runner_Report.xdo
#     service: PublicReportService
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Prefer the interpreter already on PATH (the activated venv), and fall
# back to the project venv only if that one cannot import PyYAML.
PY="${SPIRE_PYTHON:-$(command -v python3 || true)}"
if [[ -z "$PY" ]] || ! "$PY" -c 'import yaml' >/dev/null 2>&1; then
  for cand in /home/bhagavan/virtenv/spire/bin/python python3; do
    if command -v "$cand" >/dev/null 2>&1 && "$cand" -c 'import yaml' >/dev/null 2>&1; then
      PY="$cand"; break
    fi
  done
fi

PERSONA="${SPIRE_PERSONA:-default_dev}"
SQL=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    -f|--file)
      SQL="$(cat "${2:?Usage: $0 -f query.sql}")"; shift 2 ;;
    -p|--persona)
      PERSONA="${2:?-p needs a persona name}"; shift 2 ;;
    -h|--help)
      sed -n '2,45p' "${BASH_SOURCE[0]}" | sed 's/^# \?//'; exit 0 ;;
    *)
      SQL="$1"; shift ;;
  esac
done

if [[ -z "$SQL" ]]; then
  echo "Usage: $0 \"SELECT ...\"  |  $0 -f query.sql  |  $0 -p <persona> \"...\"" >&2
  exit 2
fi

# One coherent triple: all three from the environment, or all three from
# the persona. A partial environment falls back to the persona rather than
# pairing one pod's host with another pod's password.
RESOLVED="$("$PY" - "$ROOT" "$PERSONA" <<'PY'
import os, shlex, sys
from pathlib import Path

root, persona_name = Path(sys.argv[1]), sys.argv[2]
env = lambda k: (os.environ.get(k) or "").strip()
q = lambda v: shlex.quote(str(v or ""))

pf = root / "personas.yaml"
data = {}
if pf.exists():
    import yaml
    data = yaml.safe_load(pf.read_text()) or {}

url, user, pwd = (env("IKS_FUSION_BASE_URL"),
                  env("IKS_FUSION_USERNAME"),
                  env("IKS_FUSION_PASSWORD"))

if url and user and pwd:
    host, source = url, "environment (IKS_FUSION_*)"
    ignored = ""
else:
    ignored = ""
    if url or user or pwd:
        missing = [n for n, v in (("IKS_FUSION_BASE_URL", url),
                                  ("IKS_FUSION_USERNAME", user),
                                  ("IKS_FUSION_PASSWORD", pwd)) if not v]
        ignored = ("environment is only partly set (missing "
                   + ", ".join(missing) + "); ignoring it as a set")
    blk = ((data.get(persona_name) or {}).get("fusion") or {})
    host = blk.get("base_url") or ""
    user = blk.get("username") or ""
    pwd = blk.get("password") or ""
    source = f"personas.yaml:{persona_name}"
    if not (host and user and pwd):
        print(f"runsql.sh: no usable Fusion credentials.\n"
              f"  Set IKS_FUSION_BASE_URL/_USERNAME/_PASSWORD, or add a\n"
              f"  '{persona_name}.fusion' block to {pf}.", file=sys.stderr)
        sys.exit(2)

host = host.rstrip("/")
sr = ((data.get(persona_name) or {}).get("sql_runner") or {})
report = sr.get("report_path") or "/Custom/bhagavan/SQL_Runner_Report.xdo"
service = sr.get("service") or "PublicReportService"

print(f"RESOLVED_HOST={q(host)}")
print(f"RESOLVED_USER={q(user)}")
print(f"RESOLVED_PASS={q(pwd)}")
print(f"RESOLVED_REPORT={q(report)}")
print(f"RESOLVED_SERVICE={q(service)}")
print(f"RESOLVED_SOURCE={q(source)}")
print(f"RESOLVED_NOTE={q(ignored)}")
PY
)"

eval "$RESOLVED"

HOST="${FUSION_HOST:-$RESOLVED_HOST}"
HOST="${HOST%/}"
REPORT="${REPORT_PATH:-$RESOLVED_REPORT}"
SERVICE="${BIP_SERVICE:-$RESOLVED_SERVICE}"
IKS_FUSION_USERNAME="$RESOLVED_USER"
IKS_FUSION_PASSWORD="$RESOLVED_PASS"

if [[ "$HOST" != "$RESOLVED_HOST" ]]; then
  echo "runsql.sh: FUSION_HOST overrides the credential source's host" >&2
  echo "  credentials from : $RESOLVED_SOURCE ($RESOLVED_HOST)" >&2
  echo "  sending them to  : $HOST" >&2
  echo "  If BI Publisher answers 'invalid username or password', this" >&2
  echo "  mismatch is why." >&2
fi

if [[ "${SPIRE_SQL_VERBOSE:-0}" == "1" ]]; then
  echo "runsql.sh: host=$HOST user=$IKS_FUSION_USERNAME source=$RESOLVED_SOURCE" >&2
  echo "runsql.sh: report=$REPORT service=$SERVICE" >&2
  [[ -n "$RESOLVED_NOTE" ]] && echo "runsql.sh: note: $RESOLVED_NOTE" >&2
fi

# DBMS_XMLGEN rejects a trailing semicolon: strip it (and trailing whitespace)
SQL="$(printf '%s' "$SQL" | sed -e ':a' -e 'N' -e '$!ba' -e 's/[[:space:];]*$//')"

RESPONSE="$(mktemp)"
trap 'rm -f "$RESPONSE"' EXIT

HTTP_CODE="$(curl -s --compressed \
  -o "$RESPONSE" -w '%{http_code}' \
  -H "Content-Type: text/xml; charset=UTF-8" \
  -X POST "$HOST/xmlpserver/services/$SERVICE" \
  --data-binary @- <<EOF
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
                 xmlns:pub="http://xmlns.oracle.com/oxp/service/PublicReportService">
  <soapenv:Header/>
  <soapenv:Body>
    <pub:runReport>
      <pub:reportRequest>
        <pub:reportAbsolutePath>$REPORT</pub:reportAbsolutePath>
        <pub:attributeFormat>xml</pub:attributeFormat>
        <pub:sizeOfDataChunkDownload>-1</pub:sizeOfDataChunkDownload>
        <pub:parameterNameValues>
          <pub:item>
            <pub:name>P_SQL</pub:name>
            <pub:values><pub:item><![CDATA[$SQL]]></pub:item></pub:values>
          </pub:item>
        </pub:parameterNameValues>
      </pub:reportRequest>
      <pub:userID>${IKS_FUSION_USERNAME:?set IKS_FUSION_USERNAME}</pub:userID>
      <pub:password>${IKS_FUSION_PASSWORD:?set IKS_FUSION_PASSWORD}</pub:password>
    </pub:runReport>
  </soapenv:Body>
</soapenv:Envelope>
EOF
)"

BYTES="$(grep -o 'reportBytes>[^<]*' "$RESPONSE" | cut -d'>' -f2 || true)"

FAULT="$(grep -o 'faultstring>[^<]*' "$RESPONSE" | head -1 | cut -d'>' -f2 || true)"
if [[ -n "$FAULT" ]]; then
  # A failed statement comes back as HTTP 500 + a SOAP fault. Report the
  # ORA-* lines plainly so a bad query is never mistaken for "no rows".
  # The host and credential source are named because the most common
  # failure here is pod/credential mismatch, which the fault text alone
  # renders indistinguishable from a wrong password.
  echo "SQL FAILED (HTTP $HTTP_CODE):" >&2
  echo "  host             : $HOST" >&2
  echo "  credentials from : $RESOLVED_SOURCE" >&2
  echo "  report           : $REPORT" >&2
  grep -o 'ORA-[0-9]*[^<]*' "$RESPONSE" | head -5 >&2 || printf '%s\n' "$FAULT" >&2
  echo "--- BI Publisher fault ---" >&2
  printf '%s\n' "$FAULT" >&2
  exit 1
fi

if [[ "$HTTP_CODE" != "200" ]]; then
  echo "BI Publisher HTTP $HTTP_CODE (service: $SERVICE). Raw response:" >&2
  cat "$RESPONSE" >&2
  exit 1
fi

if [[ -z "$BYTES" ]]; then
  echo "No report data returned. Raw response:" >&2
  cat "$RESPONSE" >&2
  exit 1
fi

# Output: FORMAT=table (default), csv or xml; RAW=1 prints the full BIP output
printf '%s' "$BYTES" | base64 -d | RAW="${RAW:-0}" FORMAT="${FORMAT:-table}" "$PY" -c '
import csv, html, os, re, sys
import xml.etree.ElementTree as ET

payload = sys.stdin.read()
if os.environ["RAW"] == "1":
    print(payload); sys.exit()

# The report wraps the statement DBMS_XMLGEN output in one <XMLDATA>
# element, so the ROWSET is escaped exactly one level. Parse the wrapper
# as XML (which unescapes that level for us) instead of html.unescape()-ing
# the whole document -- that would also unescape &amp;amp; inside data values
# and corrupt any name containing an ampersand.
inner = None
try:
    wrapper = ET.fromstring(payload)
except ET.ParseError:
    wrapper = None
if wrapper is not None:
    xd = wrapper.find(".//XMLDATA")
    inner = xd.text if xd is not None else None
if not inner and "<ROWSET>" in payload:
    inner = payload                      # unframed payload (older reports)

# Some data values arrive with a bare ampersand (e.g. "Wyoming Oil & Gas"),
# which is not well-formed XML. Escape only ampersands that do not already
# begin a valid entity, so real entities are left untouched.
if inner:
    inner = re.sub(r"&(?!(?:amp|lt|gt|quot|apos|#[0-9]+|#x[0-9A-Fa-f]+);)",
                   "&amp;", inner)

if not inner or not inner.strip() or "<ROW>" not in inner:
    print("(no rows returned)")
    print("0 row(s)", file=sys.stderr)
    sys.exit()

if os.environ["FORMAT"] == "xml":
    print(inner.strip()); sys.exit()

rows, cols = [], []
for r in ET.fromstring(inner.strip()).findall("ROW"):
    rec = {}
    for c in r:
        if c.tag not in cols:
            cols.append(c.tag)          # DBMS_XMLGEN omits NULL columns, so collect all
        rec[c.tag] = (c.text or "").strip()
    rows.append(rec)

if os.environ["FORMAT"] == "csv":
    w = csv.writer(sys.stdout)
    w.writerow(cols)
    for rec in rows:
        w.writerow([rec.get(c, "") for c in cols])
    print(f"{len(rows)} row(s)", file=sys.stderr)
    sys.exit()

widths = [max([len(c)] + [len(rec.get(c, "")) for rec in rows]) for c in cols]
line = lambda vals: "  ".join(v.ljust(w) for v, w in zip(vals, widths)).rstrip()
print(line(cols))
print(line(["-" * w for w in widths]))
for rec in rows:
    print(line([rec.get(c, "") for c in cols]))
print(f"\n{len(rows)} row(s)")'
