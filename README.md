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
> The current release of this fork is **`v0.21.7.0`**.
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

## What's new in v0.21.7.0

### AuxPoW (merged mining with Litecoin / Scrypt)

- AuxPoW chain ID: `0x02c2` (`706`)
- `VERSION_AUXPOW = 0x100` (bit 8 of the block version)
- `fStrictChainId = true` (an AuxPoW block must carry this chain's ID)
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
- Added the fixed seed `5.222.39.105:9223` (Helsinki). The built-in fixed
  seed list in the `v0.21.7.0` binaries also still contains
  `108.165.15.103:9223` (Houston), but Houston is not running an LC2 node.

### Wallet compatibility

This release keeps the existing LitecoinII chain and wallet formats unchanged:

- Address prefixes are unchanged: `L` (P2PKH), `3` (P2SH), `M`
  (P2SH-wrapped), bech32 `lc2`, and MWEB `lc2mweb`.
- Keys, the genesis block, and the existing RPCs are preserved.
- Existing `wallet.dat` files continue to work.
- Compatible with **Subspace Wallet**.

### Pool and Mining-Dutch upgrade notes

- AuxPoW mining RPCs: `createauxblock`, `submitauxblock`, `getauxblock`.
- `getblockheader <hash> false` returns the standard 80-byte pure header
  (no AuxPoW data), for compatibility with eIquidus and ElectrumX.
- `MIN_PEER_PROTO_VERSION = 31800`, so a `v0.21.7.0` node can still sync
  pre-fork blocks from `v0.21.6.0` peers.
- Pools should upgrade their nodes before height 165,000 if they intend to
  produce or accept AuxPoW blocks, and should check the MWEB pegout and
  extradata rules that activate at the same height.

### Upgrade requirement

`v0.21.7.0` is a **hard fork at height 165,000**. Every node, pool, exchange
and wallet should upgrade to `v0.21.7.0` before that height. Nodes left on
`v0.21.6.0` or older will reject AuxPoW blocks and split off onto a separate
chain.

### Multi-coin merge-mining test

A private regtest run used the released `v0.21.7.0` binaries with Miningcore
(the multi-aux build used by the Shed pool), with Litecoin as the parent chain
and Dogecoin, Soqucoin and LC2 as auxiliary chains. LC2 accepted 6 AuxPoW
blocks from that shared parent work while MWEB was active, one of them
containing an MWEB transaction, and a second LC2 node synced them over P2P.
Dogecoin and Soqucoin accepted their own AuxPoW blocks from the same work.
One pool-integration gap was found: Miningcore could not confirm the LC2
blocks for payout accounting, because LC2 `getblock` does not return the
`auxpow` data that Dogecoin and Soqucoin return. Details, chain IDs and pool
configuration notes are in
[doc/auxpow-merge-mining-test.md](doc/auxpow-merge-mining-test.md).

## Downloads

The `v0.21.7.0` binaries are attached to the
[v0.21.7.0 release](https://github.com/b0rg-collective/litecoinII/releases/tag/v0.21.7.0)
together with `SHA256SUMS.txt`. Verify the checksums before running a binary.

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
listed here.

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
