# SealLink operator infrastructure

Development home for the network services shared by multiple applications. The first working component is a local proof mirror with one public fixture. It serves loopback HTTP only, makes no ledger or account decisions and holds no operator credentials.

## Reproduce a mirror change

Use Python 3.11 or newer with the standard library. The check starts two temporary listeners on dynamically assigned ports, fetches the signed bytes, stops the first listener, reads the same bytes from the second, and checks incorrect ID, type and content. Both listeners share a fixture in this lab. Independent retention needs separate administrators and stores.

```sh
python3 -I -B lab/mirror.py --check
python3 -I -B lab/mirror.py --port 8091
```

With that process running, use another terminal and a local [Go reader](https://github.com/relux-works/seallink-go).

```sh
curl -fsS http://127.0.0.1:8091/envelopes/seallink-notary%2F2/d5faff1b8a403261fd7bae950451d6439ad6b34894a2c151e7ce24ec3c38c254
addr=ea14cb9f34cc99d6930a879c5ff16ebd8995ce28f1e2abebd1da7a44188bd3f2
curl -fsS "http://127.0.0.1:8091/objects/$addr" | ../seallink-go/.temp/seallink "$addr"
```

The result is a 7,554-byte match on stdout. The candidate list is illustrative. Every candidate still needs independent policy, signature, lineage and status checks. The synthetic archived example lacks a live lifecycle. Stop the local service with Ctrl-C. The tool creates no files.

[Operator architecture](docs/operator.md) · [Upstream wire corpus](https://github.com/relux-works/seallink-spec/blob/9abfe735c417efbc908a0e4c7a40f26bf2eabf57/vectors/pqc-wire-v2.json) · [Fixture license](fixtures/LICENSE.md)

`fixtures/notary.jcs` is the exact UTF-8 `envelope_jcs` of `B-ml-dsa-65-notary` from that corpus, with no appended LF.
