#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TARGET_DIR="${TARGET_DIR:-$PROJECT_ROOT/certs}"
REPORT_FILE="${REPORT_FILE:-$TARGET_DIR/cert-search-report.txt}"

DEFAULT_KEYWORDS="corp,corporate,proxy,zscaler,fortinet,palo alto,checkpoint,bluecoat,netskope,security,inspection,comerc"
KEYWORDS_RAW="${KEYWORDS:-$DEFAULT_KEYWORDS}"
IFS=',' read -r -a KEYWORDS <<< "$KEYWORDS_RAW"

SEARCH_DIRS=(
  "/usr/local/share/ca-certificates"
  "/usr/share/ca-certificates"
  "/etc/ssl/certs"
  "/etc/pki/ca-trust/source/anchors"
  "$HOME/.pki"
  "$HOME/.config"
)

if [[ -n "${EXTRA_DIRS:-}" ]]; then
  IFS=':' read -r -a EXTRA <<< "$EXTRA_DIRS"
  SEARCH_DIRS+=("${EXTRA[@]}")
fi

mkdir -p "$TARGET_DIR"
: > "$REPORT_FILE"

echo "[info] Iniciando busca de certificados no host..."
echo "[info] Relatório: $REPORT_FILE"

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT
all_candidates="$tmp_dir/all_candidates.txt"
: > "$all_candidates"

for dir in "${SEARCH_DIRS[@]}"; do
  [[ -d "$dir" ]] || continue
  find "$dir" -type f \( -iname "*.crt" -o -iname "*.pem" -o -iname "*.cer" \) 2>/dev/null >> "$all_candidates" || true
done

sort -u "$all_candidates" -o "$all_candidates"

if [[ ! -s "$all_candidates" ]]; then
  echo "[warn] Nenhum certificado encontrado nos diretórios padrão."
  echo "Nenhum certificado encontrado." >> "$REPORT_FILE"
  exit 0
fi

results="$tmp_dir/results.tsv"
: > "$results"

while IFS= read -r cert_file; do
  subject="$(openssl x509 -in "$cert_file" -noout -subject 2>/dev/null | sed 's/^subject=//' || true)"
  issuer="$(openssl x509 -in "$cert_file" -noout -issuer 2>/dev/null | sed 's/^issuer=//' || true)"

  [[ -n "$subject" || -n "$issuer" ]] || continue

  combined="$(printf "%s %s %s" "$cert_file" "$subject" "$issuer" | tr '[:upper:]' '[:lower:]')"
  score=0

  for kw in "${KEYWORDS[@]}"; do
    clean_kw="$(echo "$kw" | xargs)"
    [[ -n "$clean_kw" ]] || continue
    if [[ "$combined" == *"${clean_kw,,}"* ]]; then
      score=$((score + 1))
    fi
  done

  printf "%s\t%s\t%s\t%s\n" "$score" "$cert_file" "$subject" "$issuer" >> "$results"
done < "$all_candidates"

if [[ ! -s "$results" ]]; then
  echo "[warn] Arquivos encontrados, mas nenhum em formato X509 legível."
  echo "Nenhum certificado X509 legível encontrado." >> "$REPORT_FILE"
  exit 0
fi

sort -t$'\t' -k1,1nr -k2,2 "$results" > "$tmp_dir/sorted.tsv"

copied=0
auto_dir="$TARGET_DIR/auto-found"
mkdir -p "$auto_dir"

{
  echo "# Relatório de busca de certificado corporativo"
  echo ""
  echo "Palavras-chave: $KEYWORDS_RAW"
  echo ""
  echo "## Top candidatos"
} >> "$REPORT_FILE"

while IFS=$'\t' read -r score cert_file subject issuer; do
  echo "- score=$score | file=$cert_file" >> "$REPORT_FILE"
  echo "  subject=$subject" >> "$REPORT_FILE"
  echo "  issuer=$issuer" >> "$REPORT_FILE"

  if [[ "$score" -gt 0 && "$copied" -lt 5 ]]; then
    base_name="$(basename "$cert_file")"
    safe_name="candidate-${copied}-${base_name%.*}.crt"
    if openssl x509 -in "$cert_file" -outform PEM -out "$auto_dir/$safe_name" 2>/dev/null; then
      copied=$((copied + 1))
    fi
  fi
done < <(head -n 20 "$tmp_dir/sorted.tsv")

echo "" >> "$REPORT_FILE"
echo "## Resultado" >> "$REPORT_FILE"
if [[ "$copied" -gt 0 ]]; then
  echo "Copiados $copied certificados candidatos para: $auto_dir" >> "$REPORT_FILE"
  echo "[ok] Copiados $copied certificados candidatos para $auto_dir"
else
  echo "Nenhum candidato com score > 0 foi copiado automaticamente." >> "$REPORT_FILE"
  echo "[warn] Nenhum candidato com score > 0 foi copiado automaticamente."
fi

echo "[ok] Busca finalizada. Revise: $REPORT_FILE"
