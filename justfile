config := "config/production.yaml"

# Lint and validate the zone files (no credentials needed).
check:
    uv run yamllint .
    uv run python check_targets.py zones/*.yaml
    CLOUDFLARE_API_TOKEN=${CLOUDFLARE_API_TOKEN:-unused} uv run octodns-validate --config-file {{config}}  # validate never calls Cloudflare

# Show what a sync would change (needs CLOUDFLARE_API_TOKEN).
plan:
    uv run octodns-sync --config-file {{config}}

# Apply. CI does this on merge to main; run by hand only to recover.
apply:
    uv run octodns-sync --config-file {{config}} --doit

# Re-export the live zone (e.g. after a dashboard edit) into a scratch dir.
dump dir="dump":
    uv run octodns-dump --config-file {{config}} --output-dir {{dir}} bioconductor.org. cloudflare
