import os
import sys

WEIGHTS = (7, 9, 10, 5, 8, 4, 2)


def judge(raw: bytes) -> tuple:
    if len(raw) >= 65:
        return 1, b"error too-large\n"
    if raw.endswith(b"\n"):
        raw = raw[:-1]
    if any(not (48 <= byte <= 57 or byte == 45) for byte in raw):
        return 1, b"error bad-char\n"
    if b"-" not in raw:
        return 1, b"error bad-char\n"
    if len(raw) != 9:
        return 1, b"error bad-length\n"
    if raw[7] != 45 or 45 in raw[:7] or raw[8] == 45:
        return 1, b"error bad-char\n"
    remainder = sum((byte - 48) * weight for byte, weight in zip(raw[:7], WEIGHTS)) % 11
    if remainder == 1 or raw[8] - 48 != (0 if remainder == 0 else 11 - remainder):
        return 1, b"error bad-check\n"
    return 0, b"fi-business-id " + raw + b"\n"


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 1 or (argv[0].startswith("-") and argv[0] not in ("-", "-h", "--help")):
        sys.stderr.buffer.write(b"usage: fi-business-id-check <file>\n")
        return 2
    path = argv[0]
    if path in ("-h", "--help"):
        sys.stdout.buffer.write(b"fi-business-id-check <file>\nCheck one saved Finnish Business ID.\n")
        return 0
    try:
        if path == "-":
            raw = sys.stdin.buffer.read(65)
        else:
            if os.path.islink(path):
                sys.stdout.buffer.write(b"error symlink\n")
                return 1
            fd = os.open(path, os.O_RDONLY)
            try:
                raw = os.read(fd, 65)
            finally:
                os.close(fd)
    except OSError:
        sys.stdout.buffer.write(b"error unreadable\n")
        return 1
    code, output = judge(raw)
    sys.stdout.buffer.write(output)
    return code


if __name__ == "__main__":
    sys.exit(main())
