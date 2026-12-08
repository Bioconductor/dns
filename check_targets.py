"""Fail if a hostname target lacks its trailing dot.

octoDNS accepts `value: example.org` (no dot) and would push it to Cloudflare as-is.
Usage: python check_targets.py zones/*.yaml
"""

import sys

import yaml

HOST_KEYS = {"CNAME": None, "ALIAS": None, "NS": None, "PTR": None, "DNAME": None,
             "MX": "exchange", "SRV": "target"}


def bad_targets(zone):
    for name, records in (zone or {}).items():
        for rec in records if isinstance(records, list) else [records]:
            key = HOST_KEYS.get(rec.get("type"), False)
            if key is False:
                continue
            values = rec.get("values") or [rec.get("value")]
            for v in values:
                host = v.get(key) if key and isinstance(v, dict) else v
                if isinstance(host, str) and not host.endswith("."):
                    yield f"{name or '@'} {rec['type']}: {host!r} needs a trailing dot"


if __name__ == "__main__":
    if len(sys.argv) == 1:  # self-check
        zone = yaml.safe_load("a: {type: CNAME, value: x.org}\nb: {type: CNAME, value: x.org.}\n"
                              "c: {type: MX, values: [{exchange: m.org, preference: 1}]}\n"
                              "d: [{type: TXT, value: x.org}]\n")
        assert [e.split()[0] for e in bad_targets(zone)] == ["a", "c"], list(bad_targets(zone))
        print("self-check ok")
        sys.exit(0)
    errors = [e for path in sys.argv[1:] for e in bad_targets(yaml.safe_load(open(path)))]
    print("\n".join(errors) or "targets ok")
    sys.exit(bool(errors))
