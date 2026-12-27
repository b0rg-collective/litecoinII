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
- Added live fixed seeds:
  - `5.222.39.105:9223` (Helsinki)
  - `108.165.15.103:9223` (Houston)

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

## Downloads

Linux x86_64 binaries for `v0.21.7.0` are attached to the
[v0.21.7.0 release](https://github.com/b0rg-collective/litecoinII/releases/tag/v0.21.7.0)
together with `SHA256SUMS.txt`. Verify the checksums before running a binary.

## Seeds and addnodes

```
seednode=lc2-seed.shed-p00l.com
addnode=5.222.39.105:9223
addnode=108.165.15.103:9223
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
