# bioconductor.org DNS

DNS records for `bioconductor.org`, kept as YAML in this repository and applied to
Cloudflare by [octoDNS](https://github.com/octodns/octodns).

## Background

DNS maps names like `support.bioconductor.org` to the servers and services behind them.
It also holds records that other services check, such as mail routing, email
authentication (SPF, DKIM, DMARC) and domain-ownership checks for GitHub Pages and
other services.

The `bioconductor.org` zone moved from AWS Route53 to Cloudflare in September 2026. The
domain is still registered through Route53 Domains, which points to Cloudflare's
nameservers. Records used to be edited by hand in a web console, which left no record
of who changed what or why, and made every change depend on one person with access.
This repository replaces that:

- **`zones/bioconductor.org.yaml` is the source of truth.** Every record in the zone is
  in that file.
- **Changes are pull requests.** CI shows exactly what will change in Cloudflare,
  two maintainers review it, and merging applies it.
- **History is the git log.** `git log -p zones/` shows every change, who made it and
  the PR that discussed it.

The file started as a direct export of the live zone (2026-12-08). It contained no
changes to the records.

## Workflow

1. Create a branch, edit `zones/bioconductor.org.yaml`, and open a pull request. Say
   in the description what the record is for and who asked for it.
2. CI lints and validates the file and comments the **plan**: the exact creates,
   updates and deletes Cloudflare will see. Read it; it is what will happen.
3. One approval is required, then merge. Changes to `zones/bioconductor.org.yaml`
   need it from a code owner (lshep, vjcitn, jwokaty, seandavi); other files take
   any reviewer's approval. CI applies the plan within a minute or two.
4. Check the result: `dig +short <name>.bioconductor.org` (add `TXT`, `MX`, etc. for
   other types). New records resolve right away. For changed records, resolvers may
   keep the old answer for up to the old TTL.

**Don't edit records in the Cloudflare dashboard.** The next merge reverts dashboard
edits, and a nightly job fails when Cloudflare and this file disagree. In an emergency,
make the dashboard edit and then open a PR that makes the file match.

## File format

Each top-level key is a name **relative to `bioconductor.org`**: `support` means
`support.bioconductor.org`, and `''` is the apex (`bioconductor.org` itself).

```yaml
support:              # support.bioconductor.org
  ttl: 300            # seconds resolvers may cache the answer; 300 is a good default
  type: CNAME
  value: target.example.org.
```

Rules that trip people up (`just check` and CI catch all of them):

- **Hostnames in values end with a dot** (`example.org.`). octoDNS itself would push
  the value without the dot, which breaks the record; `check_targets.py` catches it.
- **Keys are sorted.** Record names are sorted, and so are the keys inside each record
  (`ttl`, `type`, `value`). Put a new record where it belongs alphabetically.
- **One value uses `value:`; several use `values:`** followed by a list.
- **Several types on one name become a list** of records under that name (see the apex
  at the top of the file).
- **Semicolons in TXT values are escaped** as `\;`. This matters for DKIM, DMARC and
  SPF records.
- **A CNAME can't share its name with any other record.** Use a different name, or an
  A record.

## Examples

### Point a name at a server (A)

```yaml
newservice:
  ttl: 300
  type: A
  value: 149.165.153.78
```

Use `values:` with a list for several addresses. IPv6 addresses use type `AAAA`.

### Point a name at a hosted service (CNAME)

Use this for GitHub Pages, Netlify and similar services that give you a hostname rather
than an IP address.

```yaml
bioc2027:
  ttl: 300
  type: CNAME
  value: bioconductor.github.io.
```

For GitHub Pages, also add the repository's custom domain in its Pages settings, and
the domain-verification TXT record GitHub shows you (next example).

### Prove ownership to a service (TXT)

GitHub, Google, mail providers and others ask you to publish a token as a TXT record.
They tell you the name and the value.

```yaml
_github-pages-challenge-bioconductor.bioc2027:
  ttl: 300
  type: TXT
  value: 0123456789abcdef0123456789abcd
```

If the name already has TXT records (common at the apex, `''`), add the token to that
record's `values:` list. Don't create a second TXT record with the same name.

### Email authentication (TXT with semicolons)

DMARC, DKIM and SPF records contain semicolons, which must be escaped:

```yaml
_dmarc.lists:
  ttl: 300
  type: TXT
  value: v=DMARC1\; p=reject\; rua=mailto:dmarc@example.org
```

### Mail routing (MX)

```yaml
lists:
  ttl: 900
  type: MX
  values:
  - exchange: mx1.example.org.
    preference: 10
  - exchange: mx2.example.org.
    preference: 20
```

### Change or remove a record

Edit the value and the plan shows an **Update**. Delete the block and the plan shows a
**Delete**. Rename the key and the plan shows a Delete and a Create.

### Cloudflare options

Cloudflare-specific settings go under `octodns: cloudflare:`. `proxied: true` (the
orange cloud) sends traffic through Cloudflare's proxy and CDN. Leave it off unless you
know the service needs it. `auto-ttl` is set automatically for proxied records.
`comment` is a note that shows in the Cloudflare dashboard.

```yaml
newservice:
  octodns:
    cloudflare:
      comment: Workshop site, contact jdoe
  ttl: 300
  type: A
  value: 149.165.153.78
```

Other record types (CAA, SRV, …):
[octoDNS records](https://github.com/octodns/octodns/blob/main/docs/records.md).

## Not managed here

- Records marked `octodns: ignored: true` (e.g. `reviewer`). Cloudflare Workers
  custom domains create these, and they're read-only in Cloudflare.
- Apex NS records, page rules and other Cloudflare zone settings.
- The registrar (Route53 Domains) and the nameserver delegation.

## Local use

Requires [uv](https://docs.astral.sh/uv/) and [just](https://just.systems/).

```sh
just check                                  # lint + validate, no credentials
CLOUDFLARE_API_TOKEN=... just plan          # dry run against Cloudflare
just dump                                   # re-export the live zone into ./dump
```

Because the zone is plain YAML, scripts can read and edit it (e.g. with
[ruamel.yaml](https://yaml.dev/doc/ruamel.yaml/), which keeps formatting). Run
`just check` afterward.

octoDNS refuses runs that would update or delete more than 30% of existing records,
which protects against a mangled file.

## CI credentials

Repository secret `CLOUDFLARE_API_TOKEN`: a Cloudflare API token limited to the
`bioconductor.org` zone with **Zone · DNS · Edit** and **Zone · Zone · Read**.
Pull requests from forks don't get the secret, so open them from branches in this
repository.
