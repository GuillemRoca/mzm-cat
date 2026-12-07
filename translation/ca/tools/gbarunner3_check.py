#!/usr/bin/env python3
"""Checks that a built ROM keeps the instructions GBARunner3 patches at fixed addresses.

GBARunner3 (the GBA hypervisor for DSi and 3DS) has a per-game config,
configs/BMXP00.json for the EU game, listing ROM addresses of ARM MSR/MRS instructions that
it rewrites before the BIOS starts. With that list it turns its JIT off, so the addresses must
hold the same instructions as in vanilla EU: a word it can't handle there stops it with a
breakpoint before the boot logo, and moved instructions run unpatched. linker.ld keeps the
transfer ROM (the only listed code the Catalan build would move) at its vanilla address.

usage: gbarunner3_check.py BASE_ROM ROM...
"""
import sys

# github.com/Gericom/GBARunner3, develop, configs/BMXP00.json: "jitPatchAddresses"
BMXP00_JIT_PATCH_ADDRESSES = (
    0x080000C4, 0x080000D0, 0x08000114, 0x080001E4, 0x080001F0, 0x08000210, 0x0800021C,
    0x0800022C,  # crt0
    0x0876A6BC, 0x0876A6C8, 0x0876A70C, 0x0876A7E0, 0x0876A7EC, 0x0876A80C, 0x0876A818,
    0x0876A828,  # sTransferRom, the multiboot image (cable_link_data)
    0x087D80E4, 0x087D80EC, 0x087D80F4,  # NES Metroid, at its fixed load address
)


def word(rom, address):
    offset = address - 0x08000000
    return int.from_bytes(rom[offset:offset + 4], "little")


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__.strip().splitlines()[-1])
    with open(argv[1], "rb") as f:
        base = f.read()
    failed = False
    for path in argv[2:]:
        with open(path, "rb") as f:
            rom = f.read()
        bad = [(a, word(base, a), word(rom, a)) for a in BMXP00_JIT_PATCH_ADDRESSES
               if word(base, a) != word(rom, a)]
        for address, want, got in bad:
            print(f"error: {path}: 0x{address:08X} is {got:08X}, vanilla EU has {want:08X}",
                  file=sys.stderr)
        if bad:
            failed = True
        else:
            print(f"{path}: all {len(BMXP00_JIT_PATCH_ADDRESSES)} GBARunner3 patch addresses "
                  "match vanilla EU")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
