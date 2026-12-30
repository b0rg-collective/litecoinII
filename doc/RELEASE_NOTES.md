# LitecoinII Core v0.21.7.3 Release Notes

## Planned Merge-Mining Upgrade Cancelled

The planned AuxPoW merge-mining upgrade (formerly scheduled for block **165,000**)
has been **CANCELLED**.

- **Action required before block 165,000 (~January 17, 2027):** Upgrade to
  **v0.21.7.3**, or return to **v0.21.6.0**.
- Nodes still running **v0.21.7.0**, **v0.21.7.1**, or **v0.21.7.2** will split
  off from the LitecoinII network at block **165,000**.
- **Drop-in upgrade:** No reindex, no wallet or address changes. Same chain as v0.21.6.0.
- **Proposal preserved:** All code from the cancelled merge-mining proposal (v0.21.7.2)
  is preserved on the `auxpow-merge-mining-proposal` branch in
  [b0rg-collective/litecoinII](https://github.com/b0rg-collective/litecoinII/tree/auxpow-merge-mining-proposal).

## Changes in v0.21.7.3

- Disabled AuxPoW and block-165,000 activation permanently (`INT_MAX`) on mainnet,
  testnet, and regtest so nodes follow the existing chain rules indefinitely.
- Retained general node stability and robustness improvements from v0.21.7.2.
- Updated documentation to reflect the cancelled upgrade.

## Upgrade Instructions

1. Back up `wallet.dat`.
2. Stop your existing node or wallet.
3. Replace the binaries with `v0.21.7.3` (or revert to `v0.21.6.0`).
4. Restart. No reindex is required.
5. Verify with `litecoinII-cli getnetworkinfo` (`/LitecoinII:0.21.7.3/`).
