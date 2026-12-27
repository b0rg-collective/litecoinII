# LC2 multi-coin merge-mining tests (private regtest)

## v0.21.7.1 retest (27 December 2026 — PASSED)

This section records the private regtest retest of LitecoinII Core `v0.21.7.1`
portable Linux binaries (chain ID `7205` / `0x1c25`, Dogecoin-compatible
`getblock` `auxpow` output, Houston fixed seed removed). No mainnet node,
pool, or relay was involved.

### Setup

| Role | Software |
| --- | --- |
| Parent chain | Litecoin Core `v0.21.5.8`, regtest |
| Auxiliary chain | Dogecoin Core `v1.14.9`, regtest |
| Auxiliary chain | Soqucoin `v2.6.1`, regtest |
| Auxiliary chain | LitecoinII Core `v0.21.7.1` portable Linux (`/LitecoinII:0.21.7.1/`), regtest, two connected nodes |
| Pool | Miningcore (NINJAK1DD fork with multi-aux merged-mining support), fresh throwaway PostgreSQL database, `paymentProcessing.interval = 15` |
| Miner | CPU Scrypt Stratum client submitting real block-level shares |

The pool ran Litecoin as the parent chain with three auxiliary chains
(`doge-aux`, `soq-aux`, `lc2-aux`), each with a fixed auxiliary payout
address. LC2 regtest MWEB activation was delayed to height 432 with
`-vbparams=mweb:0:999999999999:200:209664`, and a peg-in was mined in block
432 before merged mining began. AuxPoW activates at height 150 on regtest.

### Results

- **6 merged blocks mined:** The CPU miner submitted 6 block-level shares.
  Each produced a Litecoin parent block (heights 202–207) and AuxPoW blocks on
  all three auxiliary chains.
- **LC2 accepted 6 AuxPoW blocks (heights 433–438):** Every block has version
  `0x1c250104` (AuxPoW bit `0x100` set, chain ID `0x1c25` = `7205`).
- **Small AuxPoW merkle tree (`merkle_size = 8`):** Every LC2 AuxPoW proof
  used `merkle_size = 8` (`merkle_nonce = 0`, `chain_merkle_branch_len = 3`,
  `chain_index = 7`), down from 64 in `v0.21.7.0`. Each proof's chain merkle
  branch reproduced the commitment root in the Litecoin parent coinbase, and
  each parent header hash matched the corresponding Litecoin block (202–207).
- **MWEB active on every AuxPoW block:** All 6 LC2 AuxPoW blocks contained the
  MWEB extension block (HogEx). An MWEB-to-MWEB transaction sent before mining
  confirmed in AuxPoW block 434 (hash
  `9c38a2dacc05f4fc04f6d3acae8b093bba03c5e0b2054d5f247c71d641ff5fa9`, fee
  `0.000039` LC2).
- **P2P sync verified:** The second LC2 node synced blocks 433–438 over P2P
  and ended on the exact same best block hash
  (`2af006879f895ad3943b28146c71e8cd1f0a9f39f68b84973185968aabfca2cb`).
- **Dogecoin and Soqucoin accepted 6 AuxPoW blocks each** (heights 202–207)
  from the same parent work.
- **`getblock` `auxpow.parentblock` verified:** Verbose `getblock` on LC2
  AuxPoW blocks returned the Dogecoin-compatible `auxpow` object (`tx`,
  `index`, `chainindex`, `merklebranch`, `chainmerklebranch`,
  `parentblock` = 160 hex chars / 80 bytes).
- **Miningcore confirmed all 6 LC2 blocks for payouts:** Miningcore logged
  zero `did not expose auxpow.parentblock` warnings and recorded all 6
  `lc2-aux` blocks as `type = auxpow` (matching `doge-aux` and
  `soq-aux`, instead of `auxpow-claim`). After mining 105 maturity blocks
  across the regtest chains and letting the payout processor run, Miningcore
  transitioned all 6 LC2 blocks (433–438) to `status = confirmed`,
  `confirmationprogress = 1`, with full rewards (`12.5` LC2 on blocks 433,
  435–438 and `12.500039` LC2 on block 434).
- **Standalone regtest suite (`test_auxpow_regtest.py`) passed:** Verified
  pre-activation rejection at height 149, `createauxblock` returning
  `chainid = 7205`, rejection of bad parent PoW / own chain ID / wrong aux
  chain ID, `submitauxblock` and `getauxblock`, `getblock`
  `auxpow.parentblock`, 80-byte `getblockheader <hash> false`, standalone
  Scrypt block acceptance after activation, wallet send/confirm inside an
  AuxPoW block, and a 16-slot multi-chain merkle tree containing all five
  Scrypt coins without slot collision (`DOGE: 8`, `SOQ: 11`, `PEP: 1`,
  `DC2: 9`, `LC2: 15`).

### Chain IDs (v0.21.7.1)

| Coin | AuxPoW chain ID | 16-slot index (nonce 0) | Where checked |
| --- | --- | --- | --- |
| LC2 (`v0.21.7.1`) | 7205 (`0x1c25`) | 15 | LC2 source and blocks in this test |
| Dogecoin (DOGE) | 98 (`0x0062`) | 8 | Blocks in this test; Dogecoin source |
| Soqucoin (SOQ) | 21329 (`0x5351`) | 11 | Blocks in this test |
| Pepecoin (PEP) | 63 (`0x003f`) | 1 | Pepecoin source |
| Dogecoin-II (DC2) | 7479 (`0x1d37`) | 9 | Dogecoin-II source |
| Namecoin | 1 | — | Namecoin source |
| Flokicoin | 33 (`0x21`) | — | Flokicoin source |
| Shibacoin | 74 (`0x004a`) | — | Shibacoin source |
| Dingocoin | 98 (`0x0062`) | — | Dingocoin source |
| Junkcoin | 8224 (`0x2020`) | — | Junkcoin source |

### Notes for pool operators (v0.21.7.1)

- AuxPoW RPCs: `createauxblock <address>`, `submitauxblock <hash> <auxpow>`,
  `getauxblock <hash> <auxpow>`.
- `createauxblock` returns `chainid: 7205`.
- Verbose `getblock` returns a Dogecoin-compatible `auxpow` object
  including `auxpow.parentblock`, so pools like Miningcore confirm LC2
  AuxPoW blocks for payout accounting without custom workarounds.
- `getblockheader <hash> false` returns the plain 80-byte header for
  eIquidus and ElectrumX compatibility.
- AuxPoW blocks are accepted from height **165,000** on mainnet. Standalone
  Scrypt blocks remain valid after activation.

---

## Historical run: v0.21.7.0 (27 December 2026 — superseded)

This section preserves the original `v0.21.7.0` regtest run (portable Linux
archive SHA256
`7b1d19875bd839f4da307ca2c86d04c938538dca1606f3c186b4c8c081f4b7a1`) that
identified the two pool-compatibility issues fixed in `v0.21.7.1`.

### Setup

| Role | Software |
| --- | --- |
| Parent chain | Litecoin Core `v0.21.5.8`, regtest |
| Auxiliary chain | Dogecoin Core `v1.14.9`, regtest |
| Auxiliary chain | Soqucoin `v2.6.1`, regtest |
| Auxiliary chain | LitecoinII Core `v0.21.7.0`, regtest, two nodes connected to each other |
| Pool | Miningcore (NINJAK1DD fork, with multi-auxiliary-chain merged-mining support), a separate throwaway instance with its own PostgreSQL database |
| Miner | A CPU Scrypt Stratum client submitting real shares to the pool |

The pool was configured with Litecoin as the parent and three auxiliary chains
(`mergedMining.auxChains`: Dogecoin, Soqucoin, LC2), each with a fixed
auxiliary payout address. The pool calls `createauxblock <address>` on each
auxiliary daemon and submits solved blocks with `submitauxblock`.

MWEB was active on LC2. LC2 regtest activates MWEB from the start, but the
first MWEB block needs a peg-in, so the regtest MWEB activation was delayed
with `-vbparams=mweb:0:999999999999:200:209664` (activation at height 432, the
schedule Litecoin regtest uses). A peg-in was mined in block 432. AuxPoW
activates at height 150 on LC2 regtest, and the MWEB pegout and extradata
features also activate at height 150 on regtest.

Pepecoin (PEP) and Dogecoin-II (DC2) were not run because their daemon
binaries were not available for this test.

### Results

- The CPU miner submitted 6 block-level shares. Each one produced a Litecoin
  parent block (heights 202–207) and AuxPoW blocks on all three auxiliary
  chains.
- **LC2 accepted 6 AuxPoW blocks, heights 433–438.** Every one has block
  version `0x2c20104`: AuxPoW bit `0x100` set, chain ID `0x2c2` (706).
- Each LC2 AuxPoW proof was decoded and checked: the chain merkle branch
  (length 6, tree size 64) reproduces the root committed in the Litecoin
  coinbase, the chain index (24) equals the index Dogecoin's
  `getExpectedIndex` computes for chain ID 706, and the parent header hash in
  each proof is the matching Litecoin block (heights 202–207).
- The parent coinbase commitment used `merkle_size = 64`, so the multi-chain
  merkle tree was exercised (not the single-chain size-1 case).
- All LC2 AuxPoW blocks contain the MWEB extension block (HogEx transaction).
  An MWEB-to-MWEB transaction sent before mining was confirmed in LC2 block
  434, an AuxPoW block.
- The LC2 block rewards were paid to the LC2 address configured as the pool's
  LC2 address (a legacy P2PKH address on regtest).
- The second LC2 node synced blocks 433–438 from the first node over P2P and
  ended on the same best block hash.
- Dogecoin accepted 6 AuxPoW blocks (heights 202–207, version `0x620104`,
  chain ID 98) and Soqucoin accepted 6 AuxPoW blocks (heights 202–207, version
  `0x53518104`, chain ID 21329).

### Pool-integration gap found

Miningcore accepted the work and LC2 accepted the blocks, but Miningcore
recorded every LC2 submission as uncertain (`auxpow-claim`, pending). After
`submitauxblock`, Miningcore calls `getblock` and checks
`auxpow.parentblock` to confirm the block. Dogecoin and Soqucoin return an
`auxpow` object from `getblock`, and their blocks were confirmed normally.
LC2 `getblock` (verbosity 1 and 2) does not include `auxpow` data, so
Miningcore logged "did not expose auxpow.parentblock; claim remains pending"
and the LC2 blocks were not confirmed for payout accounting.

This does not affect consensus or block acceptance. It does mean that a pool
using this Miningcore confirmation path would not credit LC2 blocks until
either LC2 `getblock` returns the `auxpow` data or the pool confirms LC2
blocks another way. This has not been changed in `v0.21.7.0`.

### Chain IDs

| Coin | AuxPoW chain ID | Where checked |
| --- | --- | --- |
| LC2 | 706 (`0x02c2`) | LC2 source and blocks in this test |
| Dogecoin (DOGE) | 98 (`0x0062`) | Blocks in this test; Dogecoin source |
| Soqucoin (SOQ) | 21329 (`0x5351`) | Blocks in this test |
| Pepecoin (PEP) | 63 (`0x003f`) | Pepecoin source |
| Dogecoin-II (DC2) | 7479 (`0x1d37`) | Dogecoin-II source |
| Namecoin | 1 | Namecoin source |
| Flokicoin | 33 (`0x21`) | Flokicoin source |
| Shibacoin | 74 (`0x004a`) | Shibacoin source |
| Dingocoin | 98 (`0x0062`) | Dingocoin source |
| Junkcoin | 8224 (`0x2020`) | Junkcoin source |

LC2's chain ID 706 is different from every ID listed above, so there is no
chain ID collision with these coins.

Separately, the AuxPoW slot formula makes LC2 (706) and Dogecoin (98) land on
the same merkle-tree slot for every merkle nonce when the tree size is 32 or
smaller. With a tree of size 64 they land on different slots. In this test
Miningcore chose tree size 64 and merkle nonce 0, and all chains were
accepted. Pools that merge-mine LC2 together with Dogecoin therefore need an
AuxPoW tree of at least 64 slots. Changing the merkle nonce does not avoid
this.

### Notes for pool operators

- AuxPoW RPCs: `createauxblock <address>`, `submitauxblock <hash> <auxpow>`,
  `getauxblock <hash> <auxpow>`.
- `createauxblock` returns the chain ID in `chainid` (706).
- The payout address given to `createauxblock` must be a valid LC2 address.
  In this test a legacy P2PKH address was used.
- AuxPoW blocks are only accepted from height 165,000 on mainnet. Standalone
  Scrypt blocks remain valid after activation.
- `getblockheader <hash> false` returns the plain 80-byte header.
- See the pool-integration gap above before relying on `getblock` to confirm
  LC2 AuxPoW blocks.

