// Copyright (c) 2009-2010 Satoshi Nakamoto
// Copyright (c) 2011 Vince Durham
// Copyright (c) 2009-2014 The Bitcoin developers
// Copyright (c) 2014-2021 Daniel Kraft
// Distributed under the MIT/X11 software license, see the accompanying
// file COPYING or http://www.opensource.org/licenses/mit-license.php.

#ifndef BITCOIN_AUXPOW_H
#define BITCOIN_AUXPOW_H

#include <consensus/params.h>
#include <primitives/pureheader.h>
#include <primitives/transaction.h>
#include <serialize.h>
#include <uint256.h>

#include <memory>
#include <string>
#include <vector>

class CBlockHeader;

/** Header for merge-mining data in the parent coinbase scriptSig. */
static const unsigned char pchMergedMiningHeader[] = { 0xfa, 0xbe, 'm', 'm' };

/**
 * Data for the merge-mining auxpow.  This uses a standard Namecoin/Dogecoin
 * wire format:
 *   1. Parent coinbase transaction (tx)
 *   2. Parent block hash (hashBlock, legacy field retained for wire compatibility)
 *   3. Merkle branch from parent coinbase to parentBlock.hashMerkleRoot
 *   4. Coinbase index in parent block (must be 0)
 *   5. Merkle branch from aux block hash to aux chain merkle root
 *   6. Index in aux chain merkle tree
 *   7. 80-byte parent block header (CPureBlockHeader)
 */
class CAuxPow
{
public:
    /* Parent coinbase transaction and its merkle proof in the parent block. */
    CTransactionRef tx;
    uint256 hashBlock;
    std::vector<uint256> vMerkleBranch;
    int nIndex;

    /* Merkle branch of the aux block hash in the aux chain merkle tree. */
    std::vector<uint256> vChainMerkleBranch;
    int nChainIndex;
    CPureBlockHeader parentBlock;

    CAuxPow() : nIndex(0), nChainIndex(0) {}

    explicit CAuxPow(CTransactionRef txIn)
        : tx(std::move(txIn)), nIndex(0), nChainIndex(0) {}

    SERIALIZE_METHODS(CAuxPow, obj)
    {
        READWRITE(obj.tx);
        READWRITE(obj.hashBlock);
        READWRITE(obj.vMerkleBranch);
        READWRITE(obj.nIndex);
        READWRITE(obj.vChainMerkleBranch);
        READWRITE(obj.nChainIndex);
        READWRITE(obj.parentBlock);
    }

    /**
     * Check the auxpow proof-of-work commitment against hashAuxBlock and nChainId.
     * Note: actual Scrypt PoW target verification of parentBlock.GetPoWHash() is
     * performed by CheckProofOfWork().
     */
    bool Check(const uint256& hashAuxBlock, int nChainId, const Consensus::Params& params, std::string* err = nullptr) const;

    /**
     * Compute a merkle root from a leaf hash, branch, and index.
     */
    static uint256 CheckMerkleBranch(uint256 hash, const std::vector<uint256>& vMerkleBranch, int nIndex);

    /**
     * Return the parent block's canonical SHA256d hash.
     */
    uint256 getParentBlockHash() const
    {
        return parentBlock.GetHash();
    }

    /**
     * Return the parent block's Scrypt PoW hash.
     */
    uint256 getParentBlockPoWHash() const
    {
        return parentBlock.GetPoWHash();
    }

    /**
     * Calculate the expected index in the aux chain merkle tree for a given
     * nonce, chain ID, and tree height h.
     */
    static int getExpectedIndex(uint32_t nNonce, int nChainId, unsigned h);

    /**
     * Initialize a minimal fake/test auxpow structure on a block header.
     */
    static std::shared_ptr<CAuxPow> createAuxPow(const CPureBlockHeader& header);

    /**
     * Attach a newly created minimal auxpow to a block header (for tests).
     */
    static void initAuxPow(CBlockHeader& header);
};

#endif // BITCOIN_AUXPOW_H
