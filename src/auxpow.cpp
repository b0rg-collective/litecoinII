// Copyright (c) 2009-2010 Satoshi Nakamoto
// Copyright (c) 2011 Vince Durham
// Copyright (c) 2009-2014 The Bitcoin developers
// Copyright (c) 2014-2021 Daniel Kraft
// Distributed under the MIT/X11 software license, see the accompanying
// file COPYING or http://www.opensource.org/licenses/mit-license.php.

#include <auxpow.h>

#include <crypto/common.h>
#include <hash.h>
#include <primitives/block.h>
#include <script/script.h>

#include <algorithm>
#include <cstring>

namespace {
bool AuxPowError(std::string* err, const char* msg)
{
    if (err) {
        *err = msg;
    }
    return false;
}
} // namespace

uint256 CAuxPow::CheckMerkleBranch(uint256 hash, const std::vector<uint256>& vMerkleBranch, int nIndex)
{
    if (nIndex == -1) {
        return uint256();
    }
    for (const uint256& branchHash : vMerkleBranch) {
        if (nIndex & 1) {
            hash = Hash(branchHash, hash);
        } else {
            hash = Hash(hash, branchHash);
        }
        nIndex >>= 1;
    }
    return hash;
}

bool CAuxPow::Check(const uint256& hashAuxBlock, int nChainId, const Consensus::Params& params, std::string* err) const
{
    if (nIndex != 0) {
        return AuxPowError(err, "AuxPow is not a generate");
    }

    if (params.fStrictChainId && parentBlock.GetChainId() == nChainId) {
        return AuxPowError(err, "Aux POW parent has our chain ID");
    }

    if (vChainMerkleBranch.size() > 30) {
        return AuxPowError(err, "Aux POW chain merkle branch too long");
    }

    if (!tx || tx->vin.empty()) {
        return AuxPowError(err, "Aux POW parent coinbase transaction is missing or empty");
    }

    // Check that the chain merkle root is in the parent coinbase
    uint256 nRootHash = CheckMerkleBranch(hashAuxBlock, vChainMerkleBranch, nChainIndex);
    std::vector<unsigned char> vchRootHash(nRootHash.begin(), nRootHash.end());
    std::reverse(vchRootHash.begin(), vchRootHash.end()); // correct endianness for coinbase script

    // Check that the parent coinbase is in the parent block's merkle tree
    if (CheckMerkleBranch(tx->GetHash(), vMerkleBranch, nIndex) != parentBlock.hashMerkleRoot) {
        return AuxPowError(err, "Aux POW merkle root incorrect");
    }

    const CScript& script = tx->vin[0].scriptSig;

    // Check that the same work is not submitted twice to our chain.
    const unsigned char* const pcHeadBegin = pchMergedMiningHeader;
    const unsigned char* const pcHeadEnd = pchMergedMiningHeader + sizeof(pchMergedMiningHeader);

    CScript::const_iterator pcHead =
        std::search(script.begin(), script.end(), pcHeadBegin, pcHeadEnd);

    CScript::const_iterator pc =
        std::search(script.begin(), script.end(), vchRootHash.begin(), vchRootHash.end());

    if (pc == script.end()) {
        return AuxPowError(err, "Aux POW missing chain merkle root in parent coinbase");
    }

    if (pcHead != script.end()) {
        // Enforce only one chain merkle root by checking that a single instance of the merged
        // mining header exists just before the root hash.
        if (script.end() != std::search(pcHead + 1, script.end(), pcHeadBegin, pcHeadEnd)) {
            return AuxPowError(err, "Multiple merged mining headers in coinbase");
        }
        if (pcHead + sizeof(pchMergedMiningHeader) != pc) {
            return AuxPowError(err, "Merged mining header is not just before chain merkle root");
        }
    } else {
        // For backward compatibility (e.g. pools omitting magic when root is at start of scriptSig).
        if (pc - script.begin() > 20) {
            return AuxPowError(err, "Aux POW chain merkle root must start in the first 20 bytes of the parent coinbase");
        }
    }

    // Ensure we are at a deterministic point in the merkle leaves by hashing
    // a nonce and our chain ID and comparing to the index.
    pc += vchRootHash.size();
    if (script.end() - pc < 8) {
        return AuxPowError(err, "Aux POW missing chain merkle tree size and nonce in parent coinbase");
    }

    const uint32_t nSize = ReadLE32(&(*pc));
    const unsigned merkleHeight = vChainMerkleBranch.size();
    if (nSize != (1u << merkleHeight)) {
        return AuxPowError(err, "Aux POW merkle branch size does not match parent coinbase");
    }

    const uint32_t nNonce = ReadLE32(&(*(pc + 4)));
    if (nChainIndex != getExpectedIndex(nNonce, nChainId, merkleHeight)) {
        return AuxPowError(err, "Aux POW wrong index");
    }

    return true;
}

int CAuxPow::getExpectedIndex(uint32_t nNonce, int nChainId, unsigned h)
{
    // Choose a pseudo-random slot in the chain merkle tree
    // but have it be fixed for a size/nonce/chain combination.
    //
    // This prevents the same work from being used twice for the
    // same chain while reducing the chance that two chains clash
    // for the same slot.
    uint32_t rand = nNonce;
    rand = rand * 1103515245 + 12345;
    rand += nChainId;
    rand = rand * 1103515245 + 12345;

    return rand % (1 << h);
}

std::shared_ptr<CAuxPow> CAuxPow::createAuxPow(const CPureBlockHeader& header)
{
    /* Build a minimal coinbase script that commits to header.GetHash(). */
    std::vector<unsigned char> inputData(header.GetHash().begin(), header.GetHash().end());
    std::reverse(inputData.begin(), inputData.end());

    // Append merkle size (1) and nonce (0) in little-endian
    unsigned char sizeAndNonce[8] = { 1, 0, 0, 0, 0, 0, 0, 0 };
    CScript coinbaseScript;
    coinbaseScript.insert(coinbaseScript.end(), pchMergedMiningHeader, pchMergedMiningHeader + sizeof(pchMergedMiningHeader));
    coinbaseScript.insert(coinbaseScript.end(), inputData.begin(), inputData.end());
    coinbaseScript.insert(coinbaseScript.end(), sizeAndNonce, sizeAndNonce + sizeof(sizeAndNonce));

    CMutableTransaction coinbase;
    coinbase.nVersion = 1;
    coinbase.vin.resize(1);
    coinbase.vin[0].prevout.SetNull();
    coinbase.vin[0].scriptSig = coinbaseScript;
    coinbase.vout.resize(1);
    coinbase.vout[0].nValue = 0;
    coinbase.vout[0].scriptPubKey = CScript() << OP_TRUE;

    auto auxpow = std::make_shared<CAuxPow>(MakeTransactionRef(std::move(coinbase)));
    auxpow->parentBlock.nVersion = 1;
    auxpow->parentBlock.hashMerkleRoot = auxpow->tx->GetHash();
    auxpow->parentBlock.nTime = header.nTime;
    auxpow->parentBlock.nBits = header.nBits;
    auxpow->parentBlock.nNonce = 0;
    auxpow->hashBlock = auxpow->parentBlock.GetHash();
    return auxpow;
}

void CAuxPow::initAuxPow(CBlockHeader& header)
{
    header.SetAuxpowVersion(true);
    header.SetAuxpow(createAuxPow(header));
}
