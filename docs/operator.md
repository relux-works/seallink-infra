# Operator boundaries and rollout

Baseline — [SealLink draft.29 through PR 3](https://github.com/relux-works/seallink-spec/tree/9abfe735c417efbc908a0e4c7a40f26bf2eabf57), SPEC-02 §1.1, SPEC-03 §§10–12 and SPEC-06 §6. The design follows Swarma's [authority boundary](https://github.com/relux-works/swarma-docs/blob/dac2201adb3e956685cd67d5c5cf10c04986401d/book/ru/06-granty.md) and [independent retrieval model](https://github.com/relux-works/swarma-docs/blob/dac2201adb3e956685cd67d5c5cf10c04986401d/book/ru/27-socialnyj-sloj.md). The pinned SealLink specification owns wire semantics.

## One independently operated site

| Unit | Owns | Exports |
|---|---|---|
| Full-node observer | Read-only indexed Namecoin node, historical registration index, independent comparison peer, local clock policy | Bounded observations with genesis, tip, history, block positions, status and gaps |
| Proof catalog | Current and historical references per typed payload ID and lineage | Candidate signed addresses, proof bundles and authenticated head references |
| Immutable mirror | Exact public bytes, digests, replication acknowledgments and retention windows | Bounded byte responses available to independent readers |
| Sponsorship | Capped funding offers and idempotent registration reservations | Funding and renewal receipts. The holder controls name outputs. |
| Executor and witness | Reservations, original quota buckets, action receipts and reconciliation | A verifiable prefix and status for authorized callers. The witness lives outside the executor backup domain. |

Only the mirror transport experiment exists today. The remaining rows specify integration boundaries. Keep signer and recovery authority outside the observer. Separate public retention from private, holder-authorized delivery. A sponsorship operator cannot appoint a profile manager.

## Replacement protocol

1. Discover more than one bootstrap source independently of the subject's current manifest. Pin network, genesis and original registration.
2. Query candidates by type and payload ID. A single payload can have several valid signing subsets. Check exact signed bytes by address and re-verify the selected chain position. Never rewrite the received representation.
3. Resolve a current record using the authenticated set head and its scope proof. Keep stale public history visibly dated. A missing proof suspends dependent actions. Retain known closures independently of this read.
4. Compare two sources at the same observation horizon. Respect the local operator's freshness limit. Recheck after a branch change. A mirror that lacks an item gives no evidence of its revocation.
5. Publish only the proof-covered delivery interval. Monitor missing items, age, restore latency, renewal headroom and journal lag. Restore the catalog from the second site before declaring a migration complete.

## Delivery gates

First exercise a writer and a read-only observer on a private two-node regtest. Preserve heights and independent raw evidence through renewal, control transfer and a scoped break. Next run the same case at two administratively independent sites. Stop all home-site services in the exercise. Require an alternate reader to resolve the same registration without the original domain. Withhold one public object and verify that the result records the missing address. Finally verify crash recovery and withdrawal reconciliation on an isolated witness. Keep general light-client observations separate from Tier 1 authorization.

The planned [Staya client](https://github.com/relux-works/staya) sits above these interfaces. Room membership, feed ranking and moderation policy remain application concerns.
