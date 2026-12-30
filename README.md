LitecoinII Core — Community Maintenance Fork
=============================================

> **CANCELLED UPGRADE NOTICE:** The planned AuxPoW merge-mining upgrade
> (formerly scheduled for block **165,000**) has been **CANCELLED**.
>
> - **Upgrade to `v0.21.7.3`** (this release), or **fall back to `v0.21.6.0`**,
>   before block **165,000** (~January 17, 2027).
> - Nodes still running **`v0.21.7.0`**, **`v0.21.7.1`**, or **`v0.21.7.2`** will
>   split off from the LitecoinII network at block **165,000**.
> - All proposal code from `v0.21.7.2` is preserved on the
>   [`auxpow-merge-mining-proposal`](https://github.com/b0rg-collective/litecoinII/tree/auxpow-merge-mining-proposal)
>   branch in case the LitecoinII community ever decides to revisit it.

> **Community maintenance fork.** This repository,
> [b0rg-collective/litecoinII](https://github.com/b0rg-collective/litecoinII),
> is maintained by **B0RG Collective**. It builds on the LitecoinII Core
> `v0.21.6.0` source recovery published by [@OBitsPlease](https://github.com/OBitsPlease)
> ([OBitsPlease/litecoinii-core](https://github.com/OBitsPlease/litecoinii-core)).
> It is **not** an official release of @OBitsPlease or of the original LitecoinII
> developers. The latest published release of this fork is **`v0.21.7.3`**.
>
> The recovery notes from the `v0.21.6.0` source are kept unchanged for
> provenance in [RECOVERY-STATUS.md](RECOVERY-STATUS.md) and
> [RECOVERY-PROVENANCE.md](RECOVERY-PROVENANCE.md).

## Quick links

| Category | Links |
| --- | --- |
| **Wallets** | [Windows Qt wallet v0.21.7.3](https://github.com/b0rg-collective/litecoinII/releases/download/v0.21.7.3/lc2-v0.21.7.3-win64.zip) (`litecoinII-qt.exe`) · [Subspace Wallet](https://SubspaceWallet.b0rgcoin.com) |
| **Nodes** | [Linux x86_64 portable](https://github.com/b0rg-collective/litecoinII/releases/download/v0.21.7.3/lc2-v0.21.7.3-linux-x86_64-portable.tgz) (glibc 2.29+, e.g. Ubuntu 20.04+) · [Windows 64-bit](https://github.com/b0rg-collective/litecoinII/releases/download/v0.21.7.3/lc2-v0.21.7.3-win64.zip) (`litecoinIId.exe`) |
| **Verify** | [SHA256SUMS.txt](https://github.com/b0rg-collective/litecoinII/releases/download/v0.21.7.3/SHA256SUMS.txt) · [All releases](https://github.com/b0rg-collective/litecoinII/releases/latest) |
| **Proposal archive** | Branch [`auxpow-merge-mining-proposal`](https://github.com/b0rg-collective/litecoinII/tree/auxpow-merge-mining-proposal) (v0.21.7.2 code preserved) |
| **Explorer** | [lc2-explorer.shed-p00l.com](https://lc2-explorer.shed-p00l.com/) |
| **Website** | [b0rgcoin.com/lc2](https://b0rgcoin.com/lc2/) |
| **Socials** | [Telegram](https://t.me/+FVT3yf_9KVQ3MDcx) · [Discord](https://discord.gg/tyFcYMPSKq) · [X](https://x.com/b0rg79) · [Bitcointalk](https://bitcointalk.org/index.php?topic=5601184.0) |

## What is LitecoinII?

LitecoinII (LC2) is a peer-to-peer digital currency derived from the Litecoin
Core codebase. It is a Scrypt-based blockchain with MWEB (MimbleWimble
Extension Blocks), using 150-second block times and the existing LitecoinII
address formats.

## What's in v0.21.7.3

`v0.21.7.3` disables the planned AuxPoW merge-mining and block-165,000 activation
rules entirely so the node follows the existing LitecoinII chain rules indefinitely,
with no consensus changes relative to `v0.21.6.0`.

- Drop-in replacement over `v0.21.6.0`, `v0.21.7.0`, `v0.21.7.1`, or `v0.21.7.2`.
- No reindex, same chain, same wallets and addresses.
- Safe fallback: `v0.21.6.0` is also compatible with the existing chain.
- Earlier community releases `v0.21.7.0`, `v0.21.7.1`, and `v0.21.7.2` are
  **cancelled** and must not be run past block 165,000.

## Upgrade instructions

1. Back up `wallet.dat`.
2. Stop your running node or wallet.
3. Replace the binaries with `v0.21.7.3` (or revert to `v0.21.6.0`).
4. Start the node or wallet. No reindex or address migration is needed.
5. Verify with `litecoinII-cli getnetworkinfo` (`/LitecoinII:0.21.7.3/`).

See [doc/RELEASE_NOTES.md](doc/RELEASE_NOTES.md) for release notes.
