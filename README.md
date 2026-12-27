LitecoinII Core — Community Maintenance Fork
=============================================

> **Community maintenance fork.** This repository,
> [b0rg-collective/litecoinII](https://github.com/b0rg-collective/litecoinII),
> is a community maintenance fork maintained by **B0RG Collective**. It builds
> on the LitecoinII Core `v0.21.6.0` source recovery published by
> [@OBitsPlease](https://github.com/OBitsPlease)
> ([OBitsPlease/litecoinii-core](https://github.com/OBitsPlease/litecoinii-core)).
> It is **not** an official release of @OBitsPlease or of the original
> LitecoinII developers, and it is not endorsed by them unless they say so.
> The current source version of this fork is **`v0.21.7.1`**. The latest
> published binaries remain the `v0.21.7.0` release until a later release is
> tagged.
>
> The recovery notes from the `v0.21.6.0` source are kept unchanged for
> provenance in [RECOVERY-STATUS.md](RECOVERY-STATUS.md) and
> [RECOVERY-PROVENANCE.md](RECOVERY-PROVENANCE.md). Those documents describe
> the earlier recovery effort, not this fork.

Live block explorer: https://lc2-explorer.shed-p00l.com/

Community: https://discord.gg/v4YGTDt65

## What is LitecoinII?

LitecoinII (LC2) is a peer-to-peer digital currency derived from the Litecoin
Core codebase. It is a Scrypt-based blockchain with MWEB (MimbleWimble
Extension Blocks), and it uses the same address formats as the existing
LitecoinII network.

## What's new in v0.21.7.1

`v0.21.7.1` is a merge-mining compatibility update on top of `v0.21.7.0`.
Mainnet AuxPoW activation is still height **165,000**, and no AuxPoW blocks
exist on mainnet yet.

### AuxPoW chain ID

- AuxPoW chain ID is now `0x1c25` (`7205`) on mainnet, testnet and regtest.
- The previous ID `0x02c2` (`706`) always occupied the same AuxPoW merkle-tree
  slot as Dogecoin (`98`) for every merkle nonce when the tree had 32 slots or
  fewer. Chain ID `7205` is odd, so it never shares Dogecoin's slot at tree
  size 2, and it coexists with Dogecoin (`98`), Soqucoin (`21329`), Pepecoin
  (`63`) and Dogecoin-II (`7479`) in a 16-slot tree, which is the smallest
  tree those four coins already need.
- `VERSION_AUXPOW = 0x100` (bit 8 of the block version) is unchanged.
- `fStrictChainId = true` is unchanged: an AuxPoW block must carry this
  chain's ID.

### Pool confirmation: `getblock` AuxPoW output

- Verbose `getblock` (verbosity 1 and 2) now includes a Dogecoin-compatible
  `auxpow` object for AuxPoW blocks: `tx`, `index`, `chainindex`,
  `merklebranch`, `chainmerklebranch` and `parentblock`.
- `auxpow.parentblock` is the 80-byte parent header hex that pool software
  such as Miningcore compares with the header it submitted.
- Non-AuxPoW blocks keep their previous `getblock` output.
- `getblockheader <hash> false` still returns the plain 80-byte header, for
  compatibility with eIquidus and ElectrumX.

### Network and seeds

- Removed the dead Houston fixed seed `108.165.15.103:9223` from the built-in
  mainnet fixed seeds.
- Built-in mainnet discovery still includes the DNS seed
  `lc2-seed.shed-p00l.com` and the Helsinki fixed seed `5.222.39.105:9223`.

### Unchanged consensus and wallet rules

This release keeps the existing LitecoinII chain and wallet formats unchanged:

- Address prefixes are unchanged: `L` (P2PKH), `3` (P2SH), `M`
  (P2SH-wrapped), bech32 `lc2`, and MWEB `lc2mweb`.
- Keys, the genesis block, block time, reward schedule, MWEB rules, and the
  existing RPCs are preserved.
- Existing `wallet.dat` files continue to work.
- Compatible with **Subspace Wallet**.
- Mainnet AuxPoW activation remains height **165,000**.

## What's new in v0.21.7.0

### AuxPoW (merged mining with Litecoin / Scrypt)

- AuxPoW was added in `v0.21.7.0`. `v0.21.7.1` changes the chain ID from
  `706` to `7205` as described above.
- Mainnet activation height: **165,000**
- Standalone Scrypt blocks remain valid alongside AuxPoW blocks after
  activation. AuxPoW blocks are rejected before height 165,000.

### Security: MWEB hardening backported from Litecoin Core

- Backports the MWEB hardening and consensus fixes from Litecoin Core
  `v0.21.5.6` through `v0.21.5.8`.
- The MWEB pegout and extradata feature activations are scheduled at the same
  coordinated mainnet height, **165,000**.

### Network and seeds

- Fixed the height-0 checkpoint so it matches the actual mainnet genesis hash
  (`fefb8200c7da35576d1d54ede22de1e69f5d8a5ee598b7535548d9632b367e3b`).
- Added a verified mainnet checkpoint at height **152,700**
  (`6031cd297f3533cff5025c71cc4cb286746faf12d43d276f31759f927259681e`).
- Replaced the dead `seeds*.lc2.online` DNS seeds with the community DNS seed
  `lc2-seed.shed-p00l.com`.
- Added the fixed seed `5.222.39.105:9223` (Helsinki).

### Pool and Mining-Dutch upgrade notes

- AuxPoW mining RPCs: `createauxblock`, `submitauxblock`, `getauxblock`.
- `createauxblock` returns the chain ID in `chainid` (`7205` in `v0.21.7.1`).
- `getblockheader <hash> false` returns the standard 80-byte pure header
  (no AuxPoW data), for compatibility with eIquidus and ElectrumX.
- Verbose `getblock` returns Dogecoin-compatible `auxpow` data for AuxPoW
  blocks, including `auxpow.parentblock`.
- `MIN_PEER_PROTO_VERSION = 31800`, so a `v0.21.7.x` node can still sync
  pre-fork blocks from `v0.21.6.0` peers.
- Pools should upgrade their nodes before height 165,000 if they intend to
  produce or accept AuxPoW blocks, and should check the MWEB pegout and
  extradata rules that activate at the same height.

### Upgrade requirement

`v0.21.7.0` introduced a **hard fork at height 165,000**. Every node, pool,
exchange and wallet should upgrade to `v0.21.7.1` before that height.
`v0.21.7.1` changes the AuxPoW chain ID, so a `v0.21.7.0` node would produce
and accept AuxPoW blocks with the old ID `706`, which `v0.21.7.1` rejects.
Nodes left on `v0.21.6.0` or older will reject AuxPoW blocks and split off
onto a separate chain.

### Multi-coin merge-mining test

A private regtest run used the released `v0.21.7.0` binaries with Miningcore
(the multi-aux build used by the Shed pool), with Litecoin as the parent chain
and Dogecoin, Soqucoin and LC2 as auxiliary chains. LC2 accepted 6 AuxPoW
blocks from that shared parent work while MWEB was active, one of them
containing an MWEB transaction, and a second LC2 node synced them over P2P.
Dogecoin and Soqucoin accepted their own AuxPoW blocks from the same work.
That `v0.21.7.0` run found two issues: Miningcore could not confirm the LC2
blocks for payout accounting, because LC2 `getblock` did not return the
`auxpow` data that Dogecoin and Soqucoin return, and chain ID `706` collided
with Dogecoin's AuxPoW slot unless the pool used a 64-slot tree. Details,
chain IDs and pool configuration notes from that historical run are in
[doc/auxpow-merge-mining-test.md](doc/auxpow-merge-mining-test.md).
`v0.21.7.1` addresses those two issues in source; a Miningcore retest of
`v0.21.7.1` has not been recorded here.

## Downloads

The `v0.21.7.0` binaries are attached to the
[v0.21.7.0 release](https://github.com/b0rg-collective/litecoinII/releases/tag/v0.21.7.0)
together with `SHA256SUMS.txt`. Verify the checksums before running a binary.
`v0.21.7.1` source is in this repository; tagged `v0.21.7.1` binaries are not
published from this change.

- **Linux x86_64, portable (recommended for most servers):**
  `lc2-v0.21.7.0-linux-x86_64-portable.tgz`. Runs on Ubuntu 20.04+, Debian 11+
  and newer Linux x86_64 systems without extra runtime packages. Includes
  `litecoinIId`, `litecoinII-cli` and `litecoinII-tx`.
- **Linux x86_64, modern glibc:** `lc2-v0.21.7.0-linux-x86_64.tgz`. For newer
  systems with glibc 2.38 or later (for example Ubuntu 24.04 or Debian 13).
  Includes `litecoinIId`, `litecoinII-cli` and `litecoinII-tx`.
- **Windows 64-bit:** `lc2-v0.21.7.0-win64.zip`. Includes the desktop wallet
  `litecoinII-qt.exe`, plus `litecoinIId.exe`, `litecoinII-cli.exe` and
  `litecoinII-tx.exe`.

## Seeds and addnodes

```
seednode=lc2-seed.shed-p00l.com
addnode=5.222.39.105:9223
```

The older `nodeNN.lc2.online` addnodes listed in earlier versions of this
README belonged to the previous project infrastructure and are no longer
listed here. Houston `108.165.15.103:9223` is no longer a built-in seed.

## Attribution

- **Litecoin Core** developers, whose codebase LitecoinII is derived from, and
  whose `v0.21.5.6`–`v0.21.5.8` MWEB fixes are backported here.
- **Bitcoin Core** developers, the upstream of Litecoin Core.
- The **original LitecoinII developers**, who created LitecoinII.
- **[@OBitsPlease](https://github.com/OBitsPlease)**, for the `v0.21.6.0`
  source recovery that this fork builds on.
- **B0RG Collective**, community maintenance of `v0.21.7.0` and later in this
  repository.

## License

LitecoinII Core is released under the terms of the MIT license. See
[COPYING](COPYING) for more information or
https://opensource.org/licenses/MIT.
