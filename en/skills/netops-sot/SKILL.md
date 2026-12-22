---
name: netops-sot
description: >-
  Safe L2/L3 network discovery, hardware identity verification, IPAM / Source of Truth (NetBox, etc.)
  reconciliation, and R0–R4 risk-gated infrastructure changes. Use when inventorying networks,
  troubleshooting switches/routers, assigning IPs, or mutating production network configs and SOT.
---

# Network Operations & Source of Truth (`netops-sot`)

Extends `AGENTS.md` for live networks, hardware devices, and Source of Truth (SOT / IPAM) databases — domains where default LLM heuristics routinely cause IP conflicts, outages, or polluted inventory records.

## 1. Risk Classes (`R0–R4`) & Approval Gates

Having `SNMP RW`, root credentials, or reachable admin UIs never grants permission to mutate state. Gate actions by actual blast radius, not prompt phrasing:

- **`R0` (Read-only):** `show`, `SNMP GET`, API `GET`, reading configs and logs — execute autonomously.
- **`R1` (Controlled Discovery):** `ARP/ICMP`, scoped scans, `LLDP/FDB`, safe CLI/API polling — execute autonomously with explicit `rate-limit`, pinned `source interface` / `source IP`, and raw timestamped capture. **Run network polls sequentially** unless parallel polling is proven safe for target management CPUs.
- **`R2` (Local Reversible Probe):** temporary `probe IP`, test container, or isolated lab rule — only within explicit task scope, with recorded `baseline`, mandatory cleanup, and verified rollback.
- **`R3` (Production or SOT Mutation):** device/service config, IPAM/NetBox writes, firewall rules, persistent network settings, single-node firmware pilot — present target identity, exact commands/payload, blast radius, success check, and rollback before acting; wait for user approval.
- **`R4` (Fleet, Critical Path, or Destructive):** bulk rollouts, reboots, routing, `VLAN` trunks, production `ACL`s, credential rotation — pilot on one controlled node first, then require separate direct confirmation before rollout.

## 2. Hardware Identity & L2/L3 Heuristics

Before mutating production or writing to SOT, confirm target identity via **at least two independent signals** (`IP + MAC`, `MAC + serial`, `LLDP chassis + live CLI model`).

Never record a single heuristic in SOT as verified fact — tag it `inferred` until corroborated:
- **`FDB` ≠ direct physical cable:** a MAC learned on a switch port shows forwarding direction only (an unmanaged switch, AP, or uplink may sit behind it). Confirm physical links via `LLDP`, two-sided port checks, or physical trace.
- **`OUI` & banners ≠ model:** `OUI → vendor/model`, `service fingerprint → hardware`, and assuming `serial = MAC` are hints, not ground truth.
- **No `ping` reply ≠ free IP:** silence on ICMP/TCP never proves an IP is unused or a host is decommissioned (the device may be powered off, firewalled, or asleep).

## 3. ARP & IP Assignment Hygiene

- On flaky L2 segments, run at least two `ARP` passes and merge the union; account for `proxy-ARP`, stale caches, hypervisor virtual MACs, and reserved DHCP/static pools.
- Before assigning any IP (including a temporary `probe IP`), run Duplicate Address Detection (`DAD` / `arping`) and check IPAM plus historical captures. Repeat `DAD` right after assignment and verify the expected MAC responds.

## 4. Source-of-Truth Hierarchy & Hard Stops

When sources disagree, resolve strictly top-down:
`1. Device live state` → `2. Fresh timestamped raw capture` → `3. Git config files` → `4. IPAM / SOT (reconciled against live state)` → `5. Task logs & session memory`.
Never pick whichever source is convenient — log the discrepancy and verify against the live device.

**Halt `R3/R4` changes immediately and report the blocker if:**
- target identity shifts or fails verification (unexpected IP, MAC, model, or state);
- no readable backup or tested rollback path exists;
- a timeout or ambiguous CLI/API output leaves state uncertain (never auto-retry — run `read-back` first!);
- the single-node pilot breaks expected behavior.

## 5. Six-Layer Verification (*"HTTP 200 Is Not Done"*)

An open port, `HTTP 200`, or CLI `OK` never proves completion on its own. Verify bottom-up:
1. **Transport** — address and port reachable from the intended interface.
2. **Protocol** — valid protocol handshake/response received.
3. **State** — target setting confirmed active via `read-back`.
4. **Function** — end-user traffic or workload actually works.
5. **Persistence** — config saved across reboots/reconnects (`startup-config` / `write memory` / service enabled on boot).
6. **SOT Sync** — live device state, IPAM/SOT records, monitoring, and docs all match.
