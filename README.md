# bioconductor.org DNS

DNS records for `bioconductor.org`, managed with [octoDNS](https://github.com/octodns/octodns).
`zones/bioconductor.org.yaml` is the source of truth; the zone is served by Cloudflare.

## Changing a record

1. Edit `zones/bioconductor.org.yaml` on a branch and open a pull request.
2. CI lints and validates the file and comments the plan, meaning the exact creates,
   updates and deletes Cloudflare will see.
3. Two approvals from the code owners (lshep, vjcitn, jwokaty, seandavi) are
   required, then merge. CI applies the plan to Cloudflare.

Example record:

```yaml
myservice:
  ttl: 300
  type: CNAME
  value: example.github.io.
```

Names are relative to `bioconductor.org` (`''` is the apex). Keys must be sorted
alphabetically; `octodns-validate` enforces it. Record types and options:
[octoDNS records](https://github.com/octodns/octodns/blob/main/docs/records.md).
Cloudflare-specific options (`proxied`, `auto-ttl`, `comment`) go under
`octodns: cloudflare:`.

Don't edit records in the Cloudflare dashboard. The next merge reverts dashboard edits,
and a nightly job fails when Cloudflare and this file disagree.

## Records not managed here

- Records marked `octodns: ignored: true` (e.g. `reviewer`) are created by Cloudflare
  Workers custom domains and are read-only in Cloudflare.
- Apex NS, page rules and other zone settings.
- The registrar (Route53 Domains) and the nameserver delegation.

## Local use

Requires [uv](https://docs.astral.sh/uv/) and [just](https://just.systems/).

```sh
just check                                  # lint + validate, no credentials
CLOUDFLARE_API_TOKEN=... just plan          # dry run against Cloudflare
just dump                                   # re-export the live zone into ./dump
```

octoDNS refuses runs that would update or delete more than 30% of existing records,
which protects against a mangled file.

## CI credentials

Repository secret `CLOUDFLARE_API_TOKEN`: a Cloudflare API token limited to the
`bioconductor.org` zone with **Zone · DNS · Edit** and **Zone · Zone · Read**.
Pull requests from forks don't get the secret, so open them from branches in this
repository.
