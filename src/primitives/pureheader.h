// Copyright (c) 2009-2010 Satoshi Nakamoto
// Copyright (c) 2009-2018 The Bitcoin Core developers
// Copyright (c) 2014-2021 Daniel Kraft
// Distributed under the MIT software license, see the accompanying
// file COPYING or http://www.opensource.org/licenses/mit-license.php.

#ifndef BITCOIN_PRIMITIVES_PUREHEADER_H
#define BITCOIN_PRIMITIVES_PUREHEADER_H

#include <serialize.h>
#include <uint256.h>

#include <cassert>
#include <cstdint>

/**
 * A block header without auxpow information.  This includes the "pure" 80-byte
 * header fields that are hashed for block identification (SHA256d) and Scrypt
 * proof-of-work, as well as the parent block header embedded inside CAuxPow.
 */
class CPureBlockHeader
{
public:
    /* AuxPoW version bit flags (Namecoin/Dogecoin standard). */
    static constexpr int32_t VERSION_AUXPOW = (1 << 8);
    static constexpr int32_t VERSION_CHAIN_START = (1 << 16);

    // header
    int32_t nVersion;
    uint256 hashPrevBlock;
    uint256 hashMerkleRoot;
    uint32_t nTime;
    uint32_t nBits;
    uint32_t nNonce;

    CPureBlockHeader()
    {
        SetNull();
    }

    SERIALIZE_METHODS(CPureBlockHeader, obj) { READWRITE(obj.nVersion, obj.hashPrevBlock, obj.hashMerkleRoot, obj.nTime, obj.nBits, obj.nNonce); }

    void SetNull()
    {
        nVersion = 0;
        hashPrevBlock.SetNull();
        hashMerkleRoot.SetNull();
        nTime = 0;
        nBits = 0;
        nNonce = 0;
    }

    bool IsNull() const
    {
        return (nBits == 0);
    }

    uint256 GetHash() const;

    uint256 GetPoWHash() const;

    int64_t GetBlockTime() const
    {
        return (int64_t)nTime;
    }

    /**
     * Extract the base version (lowest 8 bits) for AuxPoW blocks.
     */
    int32_t GetBaseVersion() const
    {
        return GetBaseVersion(nVersion);
    }

    static int32_t GetBaseVersion(int32_t ver)
    {
        return ver % VERSION_AUXPOW;
    }

    /**
     * Set the base version and chain ID (clearing any prior AuxPoW bit).
     */
    void SetBaseVersion(int32_t nBaseVersion, int32_t nChainId)
    {
        assert(nBaseVersion >= 1 && nBaseVersion < VERSION_AUXPOW);
        assert(!IsAuxpow());
        nVersion = nBaseVersion | (nChainId * VERSION_CHAIN_START);
    }

    /**
     * Extract the merged-mining chain ID from the upper 16 bits of nVersion.
     */
    int32_t GetChainId() const
    {
        return nVersion >> 16;
    }

    /**
     * Set the chain ID in the upper 16 bits of nVersion.
     */
    void SetChainId(int32_t nChainId)
    {
        nVersion %= VERSION_CHAIN_START;
        nVersion |= nChainId * VERSION_CHAIN_START;
    }

    /**
     * Check whether this header carries the AuxPoW version flag.
     */
    bool IsAuxpow() const
    {
        return (nVersion & VERSION_AUXPOW) != 0;
    }

    /**
     * Set or clear the AuxPoW version flag.
     */
    void SetAuxpowVersion(bool auxpow)
    {
        if (auxpow) {
            nVersion |= VERSION_AUXPOW;
        } else {
            nVersion &= ~VERSION_AUXPOW;
        }
    }
};

#endif // BITCOIN_PRIMITIVES_PUREHEADER_H
