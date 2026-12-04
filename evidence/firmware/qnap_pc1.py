#!/usr/bin/env python3
"""QNAP firmware image PC1 decryptor (pure Python, stdlib only).

Format (QNAP 'icpnas' container): the image is a gzip'd tar whose FIRST
`encrypted_len` bytes (footer field, typically 1 MiB) are obfuscated with the
custom PC1 stream cipher under an ASCII password; the remaining bytes are
plain; a 74-byte plaintext footer closes the file:
  magic 'icpnas' | u32 encrypted_len | model[16] | version[16] | date[16] | build[16]
Algorithm re-implemented from the public ulidtko gist / unblob handler.
Usage: qnap_pc1.py <img> <out.tgz> [--secret QNAPNASVERSION5]
"""
import struct, sys, time

def promote(c): return c if c < 0x80 else c - 0x101
def lcg(x): return 0xFFFF & (0x4E35 * x + 1)

class PC1:
    def __init__(self, secret: bytes):
        s = list(secret); self.n = len(s) // 2
        if self.n % 2 == 0: s.append(0)
        self.k = [self._table_for_acc(a, s) for a in range(256)]
        self.acc = 0; self.y = 0; self.z = 0
    def _table_for_acc(self, a, s):
        # entries are (z, y) tuples, exactly as the reference kstep returns
        ks = [0xFFFFFFFF & ((promote(s[2*i] ^ a) << 8) + (s[2*i+1] ^ a)) for i in range(self.n)]
        out = []; st = 0
        for q in ks:
            x = st ^ q; yl = lcg(x); z = 0xFFFF & (0x15A * x)
            out.append((z, yl)); st = yl
        return out
    def decrypt(self, data: bytes) -> bytes:
        n = self.n; k = self.k; out = bytearray(len(data))
        acc = self.acc; y = self.y; z = self.z
        for idx, v in enumerate(data):
            tt = k[acc]; res = 0
            for i in range(n):
                yy = y
                y, t2 = tt[i]
                z = 0xFFFF & (y + yy + 0x4E35 * (z + i))
                res ^= t2 ^ z
            kk = ((res >> 8) ^ res) & 0xFF
            r = v ^ kk; acc ^= r
            out[idx] = r
        self.acc, self.y, self.z = acc, y, z
        return bytes(out)

def main():
    img, out = sys.argv[1], sys.argv[2]
    secret = sys.argv[sys.argv.index('--secret') + 1].encode() if '--secret' in sys.argv else b'QNAPNASVERSION5'
    data = open(img, 'rb').read()
    foot = data[-74:]
    assert foot[:6] == b'icpnas', 'not a QNAP icpnas image'
    enc_len = struct.unpack('<i', foot[6:10])[0]
    model = foot[10:26].rstrip(b'\0').decode(); ver = foot[26:42].rstrip(b'\0').decode()
    print(f'model={model} version={ver} encrypted_len={enc_len} total={len(data)}')
    t = time.time()
    head = PC1(secret).decrypt(data[:enc_len])
    print(f'decrypted {enc_len} bytes in {time.time()-t:.1f}s; head={head[:4].hex()}')
    if head[:2] != b'\x1f\x8b':
        print('WARNING: result is not gzip; wrong secret?', file=sys.stderr)
    with open(out, 'wb') as f:
        f.write(head); f.write(data[enc_len:len(data) - 74])
    print('wrote', out)

if __name__ == '__main__':
    main()
