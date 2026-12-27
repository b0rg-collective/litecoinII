#!/usr/bin/env python3
import hashlib
import json
import os
import shutil
import struct
import subprocess
import tempfile
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
DAEMON = os.path.join(ROOT, "src", "litecoinIId")
CLI = os.path.join(ROOT, "src", "litecoinII-cli")
EXPECTED_CHAIN_ID = 0x1C25  # 7205
EXPECTED_VERSION_HEX = "1c250104"


def dsha256(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def scrypt_pow(header80: bytes) -> bytes:
    assert len(header80) == 80
    return hashlib.scrypt(header80, salt=header80, n=1024, r=1, p=1, dklen=32)


def compact_to_target(bits: int) -> int:
    exp = bits >> 24
    mant = bits & 0x007FFFFF
    if exp <= 3:
        return mant >> (8 * (3 - exp))
    return mant << (8 * (exp - 3))


def encode_varint(n: int) -> bytes:
    if n < 0xFD:
        return struct.pack("<B", n)
    elif n <= 0xFFFF:
        return b"\xfd" + struct.pack("<H", n)
    elif n <= 0xFFFFFFFF:
        return b"\xfe" + struct.pack("<I", n)
    else:
        return b"\xff" + struct.pack("<Q", n)


def get_expected_index(n_nonce: int, n_chain_id: int, height: int) -> int:
    rand = n_nonce & 0xFFFFFFFF
    rand = (rand * 1103515245 + 12345) & 0xFFFFFFFF
    rand = (rand + n_chain_id) & 0xFFFFFFFF
    rand = (rand * 1103515245 + 12345) & 0xFFFFFFFF
    return rand % (1 << height)


def hash_pair(left: bytes, right: bytes) -> bytes:
    return dsha256(left + right)


def build_chain_merkle(aux_hash_le: bytes, chain_id: int, merkle_size: int, merkle_nonce: int):
    """Build a multi-leaf AuxPoW chain merkle tree. Leaves are internal uint256 bytes."""
    assert merkle_size >= 1 and (merkle_size & (merkle_size - 1)) == 0
    height = merkle_size.bit_length() - 1
    index = get_expected_index(merkle_nonce, chain_id, height) if height else 0
    leaves = []
    for i in range(merkle_size):
        if i == index:
            leaves.append(aux_hash_le)
        else:
            leaves.append(dsha256(b"lc2-aux-slot" + struct.pack("<I", i)))
    branch = []
    idx = index
    level = leaves
    while len(level) > 1:
        branch.append(level[idx ^ 1])
        nxt = []
        for i in range(0, len(level), 2):
            nxt.append(hash_pair(level[i], level[i + 1]))
        level = nxt
        idx >>= 1
    return level[0], branch, index


def build_parent_coinbase(aux_hash_hex: str, merkle_size: int = 1, merkle_nonce: int = 0, chain_root_be: bytes = None) -> bytes:
    # aux_hash_hex is big-endian display hex, which is the exact byte order expected in coinbase scriptSig
    if chain_root_be is None:
        chain_root_be = bytes.fromhex(aux_hash_hex)
    assert len(chain_root_be) == 32
    mm_magic = b"\xfa\xbe\x6d\x6d"
    script_sig = mm_magic + chain_root_be + struct.pack("<II", merkle_size, merkle_nonce)

    # Minimal legacy coinbase tx (nVersion=1, 1 input, 1 output, nLockTime=0)
    tx = struct.pack("<i", 1)
    tx += encode_varint(1)
    tx += b"\x00" * 32 + struct.pack("<I", 0xFFFFFFFF)
    tx += encode_varint(len(script_sig)) + script_sig
    tx += struct.pack("<I", 0xFFFFFFFF)
    tx += encode_varint(1)
    tx += struct.pack("<q", 0)
    script_pubkey = b"\x51"  # OP_TRUE
    tx += encode_varint(len(script_pubkey)) + script_pubkey
    tx += struct.pack("<I", 0)
    return tx


def build_auxpow(
    aux_hash_hex: str,
    bits_hex: str,
    parent_version: int = 1,
    want_valid_pow: bool = True,
    ntime: int = None,
    merkle_size: int = 1,
    merkle_nonce: int = 0,
    chain_id: int = EXPECTED_CHAIN_ID,
) -> dict:
    if ntime is None:
        ntime = int(time.time())
    bits = int(bits_hex, 16)
    target = compact_to_target(bits)

    aux_hash_le = bytes.fromhex(aux_hash_hex)[::-1]
    chain_root_le, chain_branch, chain_index = build_chain_merkle(
        aux_hash_le, chain_id, merkle_size, merkle_nonce
    )
    coinbase_tx = build_parent_coinbase(
        aux_hash_hex,
        merkle_size=merkle_size,
        merkle_nonce=merkle_nonce,
        chain_root_be=chain_root_le[::-1],
    )
    cb_txid = dsha256(coinbase_tx)  # internal little-endian bytes

    prev_hash = b"\x00" * 32
    nonce = 0
    parent_hdr = None
    while True:
        hdr = struct.pack("<i32s32sIII", parent_version, prev_hash, cb_txid, ntime, bits, nonce)
        pow_val = int.from_bytes(scrypt_pow(hdr), "little")
        if (want_valid_pow and pow_val <= target) or (not want_valid_pow and pow_val > target):
            parent_hdr = hdr
            break
        nonce += 1
        if nonce > 100000:
            raise RuntimeError("Failed to find matching parent nonce")

    parent_hash = dsha256(parent_hdr)

    # CAuxPow serialization:
    # tx, hashBlock, vMerkleBranch (empty), nIndex (0), vChainMerkleBranch, nChainIndex, parentBlock (80B)
    auxpow = bytearray()
    auxpow += coinbase_tx
    auxpow += parent_hash
    auxpow += encode_varint(0)  # vMerkleBranch
    auxpow += struct.pack("<i", 0)  # nIndex
    auxpow += encode_varint(len(chain_branch))
    for node in chain_branch:
        auxpow += node
    auxpow += struct.pack("<i", chain_index)
    auxpow += parent_hdr
    return {
        "hex": auxpow.hex(),
        "parent_hdr_hex": parent_hdr.hex(),
        "chain_index": chain_index,
        "chain_branch": chain_branch,
        "merkle_size": merkle_size,
        "merkle_nonce": merkle_nonce,
    }


def build_auxpow_hex(
    aux_hash_hex: str,
    bits_hex: str,
    parent_version: int = 1,
    want_valid_pow: bool = True,
    ntime: int = None,
) -> str:
    return build_auxpow(
        aux_hash_hex,
        bits_hex,
        parent_version=parent_version,
        want_valid_pow=want_valid_pow,
        ntime=ntime,
    )["hex"]


def assert_getblock_auxpow(node, blockhash: str, submitted_auxpow_hex: str, expect_chain_branch_len: int = None):
    parent_hdr_hex = submitted_auxpow_hex[-160:]
    for verbosity in (1, 2):
        blk = node.cli("getblock", blockhash, verbosity)
        assert "auxpow" in blk, f"getblock verbosity {verbosity} missing auxpow for {blockhash}"
        aux = blk["auxpow"]
        for key in ("tx", "index", "chainindex", "merklebranch", "chainmerklebranch", "parentblock"):
            assert key in aux, f"auxpow missing {key}: {aux.keys()}"
        assert aux["parentblock"].lower() == parent_hdr_hex.lower(), (
            f"auxpow.parentblock mismatch: {aux['parentblock']} != {parent_hdr_hex}"
        )
        assert aux["index"] == 0
        assert isinstance(aux["tx"], dict) and "hex" in aux["tx"]
        if expect_chain_branch_len is not None:
            assert len(aux["chainmerklebranch"]) == expect_chain_branch_len, (
                f"Expected chainmerklebranch length {expect_chain_branch_len}, got {len(aux['chainmerklebranch'])}"
            )
    raw_hdr = node.cli("getblockheader", blockhash, False)
    assert len(raw_hdr) == 160, f"getblockheader false must stay 80 bytes, got {len(raw_hdr)//2}"
    verbose_hdr = node.cli("getblockheader", blockhash, True)
    assert "auxpow" not in verbose_hdr, "verbose getblockheader should keep the previous header-only output"


class Node:
    def __init__(self, datadir: str, rpcport: int, p2pport: int):
        self.datadir = datadir
        self.rpcport = rpcport
        self.p2pport = p2pport
        self.proc = None

    def start(self):
        cmd = [
            DAEMON,
            "-regtest",
            f"-datadir={self.datadir}",
            "-server=1",
            "-listen=1",
            f"-port={self.p2pport}",
            f"-rpcport={self.rpcport}",
            "-rpcuser=test",
            "-rpcpassword=test",
            "-fallbackfee=0.0001",
            "-txindex=0",
            "-printtoconsole=0",
            "-vbparams=mweb:-2:0",
        ]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        for _ in range(60):
            try:
                self.cli("getblockchaininfo")
                return
            except Exception:
                time.sleep(0.25)
        raise RuntimeError(f"Node on rpcport {self.rpcport} failed to start")

    def cli(self, *args, wallet=None):
        cmd = [
            CLI,
            "-regtest",
            f"-datadir={self.datadir}",
            f"-rpcport={self.rpcport}",
            "-rpcuser=test",
            "-rpcpassword=test",
        ]
        if wallet:
            cmd.append(f"-rpcwallet={wallet}")
        cmd.extend(("true" if a else "false") if isinstance(a, bool) else str(a) for a in args)
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.strip() or res.stdout.strip())
        out = res.stdout.strip()
        try:
            return json.loads(out)
        except Exception:
            return out

    def stop(self):
        if self.proc:
            try:
                self.cli("stop")
                self.proc.wait(timeout=15)
            except Exception:
                self.proc.kill()
                self.proc.wait()


def wait_sync(n1: Node, n2: Node, expected_height: int, timeout: float = 30.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        h1 = n1.cli("getblockcount")
        h2 = n2.cli("getblockcount")
        if h1 == expected_height and h2 == expected_height:
            if n1.cli("getbestblockhash") == n2.cli("getbestblockhash"):
                return
        time.sleep(0.2)
    raise RuntimeError(
        f"Nodes failed to sync to {expected_height}: n1={n1.cli('getblockcount')} n2={n2.cli('getblockcount')}"
    )


def main():
    tmp = tempfile.mkdtemp(prefix="lc2_auxpow_test_")
    d1 = os.path.join(tmp, "node1")
    d2 = os.path.join(tmp, "node2")
    os.makedirs(d1)
    os.makedirs(d2)
    n1 = Node(d1, 29441, 29451)
    n2 = Node(d2, 29442, 29452)

    try:
        print("1. Starting two connected regtest nodes...")
        n1.start()
        n2.start()
        n1.cli("addnode", f"127.0.0.1:{n2.p2pport}", "onetry")
        for _ in range(40):
            p1 = n1.cli("getpeerinfo")
            p2 = n2.cli("getpeerinfo")
            if p1 and p2 and p1[0].get("version", 0) > 0 and p2[0].get("version", 0) > 0:
                break
            time.sleep(0.2)
        assert len(n1.cli("getpeerinfo")) > 0, "Nodes did not connect"
        peer_ver = n1.cli("getpeerinfo")[0]["version"]
        print(f"   Connected! Peer protocol version: {peer_ver}")
        assert peer_ver == 70018, f"Expected protocol version 70018, got {peer_ver}"

        print("2. Creating wallets & generating addresses...")
        n1.cli("createwallet", "w1")
        n2.cli("createwallet", "w2")
        addr1 = n1.cli("getnewaddress", wallet="w1")
        addr2 = n2.cli("getnewaddress", wallet="w2")
        print(f"   node1 addr={addr1}, node2 addr={addr2}")

        print("3. Mining 148 legacy blocks on node1 and verifying P2P sync to node2...")
        n1.cli("generatetoaddress", 148, addr1)
        wait_sync(n1, n2, 148)
        print("   Both nodes synced at height 148.")

        print("4a. Verifying createauxblock is rejected before activation height 150 (at next height 149)...")
        try:
            n1.cli("createauxblock", addr1)
            raise AssertionError("createauxblock should have failed before height 150")
        except RuntimeError as e:
            assert "not active until height 150" in str(e), f"Unexpected error: {e}"
            print(f"   Correctly rejected: {e}")

        print("4b. Verifying raw AuxPoW block via submitblock is rejected at height 149 (< 150)...")
        # Take block 148's hash, build a minimal coinbase with BIP34 height 149, version=(chainid<<16)|0x104, attach valid AuxPoW, submit!
        prev_hash_148 = n1.cli("getbestblockhash")
        prev_hdr_148 = n1.cli("getblockheader", prev_hash_148, True)
        # Build coinbase with BIP34 height 149 (0x95 -> CScriptNum(149) = 0x02 0x95 0x00)
        cb_script = bytes([0x02, 149, 0x00, 0x01, 0x01])
        cb_tx = (
            struct.pack("<i", 1)
            + b"\x01"
            + b"\x00" * 32 + struct.pack("<I", 0xFFFFFFFF)
            + encode_varint(len(cb_script)) + cb_script
            + struct.pack("<I", 0xFFFFFFFF)
            + b"\x01"
            + struct.pack("<q", 50 * 100000000)
            + b"\x01\x51"
            + struct.pack("<I", 0)
        )
        cb_hash = dsha256(cb_tx)
        aux_ver = (EXPECTED_CHAIN_ID << 16) | 0x104
        ntime_149 = prev_hdr_148["time"] + 1
        bits_hex = "207fffff"
        pure_149 = struct.pack(
            "<i32s32sIII",
            aux_ver,
            bytes.fromhex(prev_hash_148)[::-1],
            cb_hash,
            ntime_149,
            int(bits_hex, 16),
            0,
        )
        hash_149_be = dsha256(pure_149)[::-1].hex()
        auxpow_149_hex = build_auxpow_hex(hash_149_be, bits_hex, parent_version=1, want_valid_pow=True, ntime=ntime_149)
        full_blk_149_hex = (pure_149 + bytes.fromhex(auxpow_149_hex) + b"\x01" + cb_tx).hex()
        rej_149 = n1.cli("submitblock", full_blk_149_hex)
        assert rej_149 == "bad-version-auxpow", f"Expected bad-version-auxpow, got: {rej_149}"
        print(f"   Correctly rejected pre-fork AuxPoW block at height 149: {rej_149}")

        print("5. Mining legacy block 149 so next height is 150 (AuxPoW activation)...")
        n1.cli("generatetoaddress", 1, addr1)
        wait_sync(n1, n2, 149)
        print("   Both nodes synced at height 149.")

        print("6. Calling createauxblock at height 150...")
        aux_tpl = n1.cli("createauxblock", addr1)
        print("   createauxblock response:", json.dumps(aux_tpl))
        assert aux_tpl["height"] == 150
        assert aux_tpl["chainid"] == EXPECTED_CHAIN_ID
        assert len(aux_tpl["hash"]) == 64
        assert len(aux_tpl["target"]) == 64 and len(aux_tpl["_target"]) == 64

        print("7a. Testing rejection of AuxPoW with BAD parent PoW...")
        bad_pow_hex = build_auxpow_hex(aux_tpl["hash"], aux_tpl["bits"], parent_version=1, want_valid_pow=False)
        res_bad_pow = n1.cli("submitauxblock", aux_tpl["hash"], bad_pow_hex)
        assert res_bad_pow is False, f"Expected False for bad parent PoW, got {res_bad_pow}"
        assert n1.cli("getblockcount") == 149
        print("   Correctly rejected AuxPoW with bad parent PoW.")

        print("7b. Testing rejection of AuxPoW where parent has OUR chain ID...")
        same_cid_parent_ver = (EXPECTED_CHAIN_ID << 16) | 0x104
        bad_parent_cid_hex = build_auxpow_hex(aux_tpl["hash"], aux_tpl["bits"], parent_version=same_cid_parent_ver, want_valid_pow=True)
        res_same_cid = n1.cli("submitauxblock", aux_tpl["hash"], bad_parent_cid_hex)
        assert res_same_cid is False, f"Expected False for same-chainID parent, got {res_same_cid}"
        assert n1.cli("getblockcount") == 149
        print("   Correctly rejected AuxPoW with parent matching our chain ID.")

        print("7c. Testing rejection of AuxPoW block with WRONG aux chain ID (98 / DOGE instead of 7205)...")
        prev_hash_149 = n1.cli("getbestblockhash")
        prev_hdr_149 = n1.cli("getblockheader", prev_hash_149, True)
        cb_script_150 = bytes([0x02, 150, 0x00, 0x01, 0x01])
        cb_tx_150 = (
            struct.pack("<i", 1)
            + b"\x01"
            + b"\x00" * 32 + struct.pack("<I", 0xFFFFFFFF)
            + encode_varint(len(cb_script_150)) + cb_script_150
            + struct.pack("<I", 0xFFFFFFFF)
            + b"\x01"
            + struct.pack("<q", 25 * 100000000)
            + b"\x01\x51"
            + struct.pack("<I", 0)
        )
        cb_hash_150 = dsha256(cb_tx_150)
        wrong_cid_ver = (98 << 16) | 0x104
        ntime_150 = prev_hdr_149["time"] + 1
        pure_wrong = struct.pack(
            "<i32s32sIII",
            wrong_cid_ver,
            bytes.fromhex(prev_hash_149)[::-1],
            cb_hash_150,
            ntime_150,
            int(bits_hex, 16),
            0,
        )
        hash_wrong_be = dsha256(pure_wrong)[::-1].hex()
        auxpow_wrong_hex = build_auxpow_hex(hash_wrong_be, bits_hex, parent_version=1, want_valid_pow=True, ntime=ntime_150)
        full_wrong_hex = (pure_wrong + bytes.fromhex(auxpow_wrong_hex) + b"\x01" + cb_tx_150).hex()
        rej_wrong_cid = n1.cli("submitblock", full_wrong_hex)
        assert rej_wrong_cid == "high-hash", f"Expected high-hash (invalid chain ID in CheckProofOfWork), got {rej_wrong_cid}"
        assert n1.cli("getblockcount") == 149
        print(f"   Correctly rejected AuxPoW block with wrong chain ID: {rej_wrong_cid}")

        print("8. Submitting VALID AuxPoW block at height 150 via submitauxblock and verifying P2P relay to node2...")
        valid_auxpow = build_auxpow(aux_tpl["hash"], aux_tpl["bits"], parent_version=1, want_valid_pow=True)
        valid_auxpow_hex = valid_auxpow["hex"]
        accepted = n1.cli("submitauxblock", aux_tpl["hash"], valid_auxpow_hex)
        assert accepted is True, f"Expected True from submitauxblock, got {accepted}"
        wait_sync(n1, n2, 150)
        tip150 = n1.cli("getbestblockhash")
        assert tip150 == aux_tpl["hash"], f"Tip mismatch: {tip150} != {aux_tpl['hash']}"
        hdr150_n1 = n1.cli("getblockheader", tip150, True)
        hdr150_n2 = n2.cli("getblockheader", tip150, True)
        raw_hdr150_n1 = n1.cli("getblockheader", tip150, False)
        raw_hdr150_n2 = n2.cli("getblockheader", tip150, False)
        assert hdr150_n1["versionHex"] == EXPECTED_VERSION_HEX, f"Unexpected versionHex: {hdr150_n1['versionHex']}"
        assert hdr150_n1["hash"] == hdr150_n2["hash"]
        assert len(raw_hdr150_n1) == 160 and raw_hdr150_n1 == raw_hdr150_n2, (
            f"getblockheader false must return 80-byte (160 hex char) pure header, got len={len(raw_hdr150_n1)}"
        )
        assert_getblock_auxpow(n1, tip150, valid_auxpow_hex, expect_chain_branch_len=0)
        assert_getblock_auxpow(n2, tip150, valid_auxpow_hex, expect_chain_branch_len=0)
        print(f"   Block 150 accepted & relayed via P2P! hash={tip150}, versionHex={hdr150_n1['versionHex']}, raw_header_bytes={len(raw_hdr150_n1)//2}")
        print("   getblock auxpow.parentblock matches the submitted parent header.")

        print("9. Testing legacy getauxblock submission at height 151...")
        aux_tpl_151 = n1.cli("createauxblock", addr1)
        valid_auxpow_151 = build_auxpow(aux_tpl_151["hash"], aux_tpl_151["bits"], parent_version=1, want_valid_pow=True)
        accepted_151 = n1.cli("getauxblock", aux_tpl_151["hash"], valid_auxpow_151["hex"])
        assert accepted_151 is True
        wait_sync(n1, n2, 151)
        assert_getblock_auxpow(n1, aux_tpl_151["hash"], valid_auxpow_151["hex"], expect_chain_branch_len=0)
        print(f"   Block 151 accepted via getauxblock & relayed via P2P! hash={aux_tpl_151['hash']}")

        print("10. Verifying standalone legacy Scrypt block is still accepted after height 150 (height 152)...")
        legacy_152 = n1.cli("generatetoaddress", 1, addr1)[0]
        wait_sync(n1, n2, 152)
        hdr152 = n1.cli("getblockheader", legacy_152, True)
        legacy_json = n1.cli("getblock", legacy_152, 1)
        assert "auxpow" not in legacy_json, "Non-AuxPoW getblock output must not include auxpow"
        print(f"   Standalone Scrypt block 152 accepted & relayed! hash={legacy_152}, versionHex={hdr152['versionHex']}")

        print("11. Verifying wallet RPCs (getbalance, sendtoaddress) + confirming tx inside an AuxPoW block...")
        bal1_before = n1.cli("getbalance", wallet="w1")
        bal2_before = n2.cli("getbalance", wallet="w2")
        assert bal1_before > 100, f"Expected mature balance on node1, got {bal1_before}"
        txid = n1.cli("sendtoaddress", addr2, 12.5, wallet="w1")
        print(f"   Sent 12.5 LC2 from node1 to node2: txid={txid}")
        # Mine block 153 as an AuxPoW block to confirm the wallet tx
        aux_tpl_153 = n1.cli("createauxblock", addr1)
        valid_auxpow_153 = build_auxpow(aux_tpl_153["hash"], aux_tpl_153["bits"], parent_version=1, want_valid_pow=True)
        assert n1.cli("submitauxblock", aux_tpl_153["hash"], valid_auxpow_153["hex"]) is True
        wait_sync(n1, n2, 153)
        bal2_after = n2.cli("getbalance", wallet="w2")
        assert abs(bal2_after - (bal2_before + 12.5)) < 1e-8, f"Expected node2 balance 12.5, got {bal2_after}"
        assert_getblock_auxpow(n1, aux_tpl_153["hash"], valid_auxpow_153["hex"], expect_chain_branch_len=0)
        print(f"   Transaction confirmed in AuxPoW block 153! node2 balance: {bal2_before} -> {bal2_after}")

        print("12. Submitting a multi-chain merkle-tree AuxPoW block (size 16) at height 154...")
        aux_tpl_154 = n1.cli("createauxblock", addr1)
        merkle_size = 16
        merkle_nonce = 0
        multi_auxpow = build_auxpow(
            aux_tpl_154["hash"],
            aux_tpl_154["bits"],
            parent_version=1,
            want_valid_pow=True,
            merkle_size=merkle_size,
            merkle_nonce=merkle_nonce,
        )
        expected_index = get_expected_index(merkle_nonce, EXPECTED_CHAIN_ID, 4)
        assert multi_auxpow["chain_index"] == expected_index
        # The 4-coin set {DOGE, SOQ, PEP, DC2} plus LC2 must occupy distinct slots at tree size 16.
        peer_ids = {"DOGE": 98, "SOQ": 21329, "PEP": 63, "DC2": 7479, "LC2": EXPECTED_CHAIN_ID}
        slots = {name: get_expected_index(merkle_nonce, cid, 4) for name, cid in peer_ids.items()}
        assert len(set(slots.values())) == 5, f"Slot collision in 16-slot tree: {slots}"
        doge_slot_size2 = get_expected_index(merkle_nonce, 98, 1)
        lc2_slot_size2 = get_expected_index(merkle_nonce, EXPECTED_CHAIN_ID, 1)
        assert doge_slot_size2 != lc2_slot_size2, "LC2 must not share Dogecoin's slot at tree size 2"
        accepted_154 = n1.cli("submitauxblock", aux_tpl_154["hash"], multi_auxpow["hex"])
        assert accepted_154 is True, f"Expected True for multi-chain AuxPoW, got {accepted_154}"
        wait_sync(n1, n2, 154)
        blk154 = n1.cli("getblock", aux_tpl_154["hash"], 1)
        assert_getblock_auxpow(n1, aux_tpl_154["hash"], multi_auxpow["hex"], expect_chain_branch_len=4)
        assert blk154["auxpow"]["chainindex"] == expected_index
        print(
            f"   Multi-chain AuxPoW block 154 accepted! chainindex={expected_index}, "
            f"branch_len=4, slots={slots}"
        )

        print("\nALL REGTEST AUXPOW + P2P + WALLET TESTS PASSED!")
    finally:
        n1.stop()
        n2.stop()
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
