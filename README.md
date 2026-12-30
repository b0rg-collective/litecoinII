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
> The latest published release of this fork is **`v0.21.7.2`**.
>
> The recovery notes from the `v0.21.6.0` source are kept unchanged for
> provenance in [RECOVERY-STATUS.md](RECOVERY-STATUS.md) and
> [RECOVERY-PROVENANCE.md](RECOVERY-PROVENANCE.md). Those documents describe
> the earlier recovery effort, not this fork.

## Quick links

| Category | Links |
| --- | --- |
| **Wallets** | [Windows Qt wallet v0.21.7.2](https://github.com/b0rg-collective/litecoinII/releases/download/v0.21.7.2/lc2-v0.21.7.2-win64.zip) (`litecoinII-qt.exe`) · [Subspace Wallet](https://SubspaceWallet.b0rgcoin.com) (also supports LC2) |
| **Nodes** | [Linux x86_64 portable](https://github.com/b0rg-collective/litecoinII/releases/download/v0.21.7.2/lc2-v0.21.7.2-linux-x86_64-portable.tgz) (glibc 2.29+, e.g. Ubuntu 20.04+) · [Windows 64-bit](https://github.com/b0rg-collective/litecoinII/releases/download/v0.21.7.2/lc2-v0.21.7.2-win64.zip) (`litecoinIId.exe`) |
| **Verify** | [SHA256SUMS.txt](https://github.com/b0rg-collective/litecoinII/releases/download/v0.21.7.2/SHA256SUMS.txt) · [All releases](https://github.com/b0rg-collective/litecoinII/releases/latest) |
| **Explorer** | [lc2-explorer.shed-p00l.com](https://lc2-explorer.shed-p00l.com/) |
| **Website** | [b0rgcoin.com/lc2](https://b0rgcoin.com/lc2/) |
| **Socials** | [Telegram](https://t.me/+FVT3yf_9KVQ3MDcx) · [Discord](https://discord.gg/tyFcYMPSKq) · [X](https://x.com/b0rg79) · [Bitcointalk](https://bitcointalk.org/index.php?topic=5601184.0) |

All nodes must run **v0.21.7.2** before block **165,000**.

## What is LitecoinII?

LitecoinII (LC2) is a peer-to-peer digital currency derived from the Litecoin
Core codebase. It is a Scrypt-based blockchain with MWEB (MimbleWimble
Extension Blocks), and it uses the same address formats as the existing
LitecoinII network.

## What's new in v0.21.7.2

`v0.21.7.2` is a recommended upgrade for all node operators, pools and
exchanges before block 165,000. It improves robustness of AuxPoW block and
header relay. It is a drop-in replacement for `v0.21.7.1`: no consensus
change, no reindex, and the same chain, wallets and addresses.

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

A private regtest run tested the `v0.21.7.1` portable Linux binaries with
Miningcore (the multi-aux build used by the Shed pool), with Litecoin as the
parent chain and Dogecoin, Soqucoin and LC2 as auxiliary chains:

- LC2 accepted 6 AuxPoW blocks (heights 433–438, chain ID `7205`) from the
  shared Litecoin parent work using an 8-slot AuxPoW merkle tree
  (`merkle_size = 8`, down from 64 in `v0.21.7.0`), with MWEB active and an
  MWEB-to-MWEB transaction confirmed in AuxPoW block 434.
- A second LC2 node synced all 6 blocks over P2P to the same best block hash.
- Dogecoin and Soqucoin accepted 6 AuxPoW blocks each from the same work.
- Verbose `getblock` returned Dogecoin-compatible `auxpow.parentblock` data,
  and Miningcore recorded all 6 LC2 blocks as `auxpow` and confirmed them for
  payouts (`status = confirmed`, `confirmationprogress = 1`) after coinbase
  maturity with zero warnings.
- The standalone regtest suite (`test_auxpow_regtest.py`) also passed,
  including a 16-slot multi-chain tree containing DOGE, SOQ, PEP, DC2 and LC2
  without slot collision.

Full results for `v0.21.7.1` (and the historical `v0.21.7.0` run) are in
[doc/auxpow-merge-mining-test.md](doc/auxpow-merge-mining-test.md).

## Downloads

The `v0.21.7.2` binaries are attached to the
[v0.21.7.2 release](https://github.com/b0rg-collective/litecoinII/releases/tag/v0.21.7.2)
together with `SHA256SUMS.txt`. Verify the checksums before running a binary.

- **Linux x86_64 (portable):**
  `lc2-v0.21.7.2-linux-x86_64-portable.tgz`. Statically linked dependencies
  (requires only `glibc >= 2.29`); runs on Ubuntu 20.04+, Debian 11+,
  RHEL/Rocky/AlmaLinux 9+ and newer Linux x86_64 systems without extra runtime
  packages. Includes `litecoinIId`, `litecoinII-cli`, `litecoinII-tx`,
  `README.md` and `COPYING`.
- **Windows 64-bit:** `lc2-v0.21.7.2-win64.zip`. Includes the desktop wallet
  `litecoinII-qt.exe`, plus `litecoinIId.exe`, `litecoinII-cli.exe`,
  `litecoinII-tx.exe`, `README.md` and `COPYING`.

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
