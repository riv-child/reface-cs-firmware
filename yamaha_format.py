"""Yamaha ROM checksum and updater DAT helpers from the Reface CS build tools."""


def sampled_lanes(image):
    values = [0, 0, 0, 0]
    for block in range(0, len(image), 0x80000):
        for offset in [0] + [1 << power for power in range(2, 19)]:
            for lane in range(4):
                values[lane] = (values[lane] + image[block + offset + lane]) & 255
    return bytes(values)


def image_checksums_valid(image):
    t = image[-8:]
    return (sampled_lanes(image) == t[:4]
            and (sum(t[:4]) & 255) == t[4]
            and ((-sum(image[:-2])) & 255) == t[6])


def read_vlq(data, position):
    value = 0
    for _ in range(4):
        v = data[position]
        position += 1
        value = (value << 7) | (v & 127)
        if v < 128:
            return value, position
    raise ValueError('invalid variable-length quantity')


def sysex_events(data):
    if data[:4] != b'MThd':
        raise ValueError('not a MIDI file')
    position = 8 + int.from_bytes(data[4:8], 'big')
    if data[position:position + 4] != b'MTrk':
        raise ValueError('missing track')
    end = position + 8 + int.from_bytes(data[position + 4:position + 8], 'big')
    position += 8
    events = []
    while position < end:
        _, position = read_vlq(data, position)
        status = data[position]
        position += 1
        if status in (0xf0, 0xf7):
            length, position = read_vlq(data, position)
            events.append((position, length, status))
            position += length
        elif status == 0xff:
            position += 1
            length, position = read_vlq(data, position)
            position += length
        else:
            raise ValueError(f'unexpected MIDI status {status:02x}')
    if position != end:
        raise ValueError('invalid track size')
    return events


def unpack_7bit(encoded):
    output = bytearray()
    for start in range(0, len(encoded), 8):
        group = encoded[start:start + 8]
        if len(group) < 2:
            raise ValueError('incomplete 7-bit group')
        mask = group[0]
        for bit, value in enumerate(group[1:]):
            if value > 127:
                raise ValueError('non-MIDI payload byte')
            output.append(value | (((mask >> (6 - bit)) & 1) << 7))
    return bytes(output)


def pack_7bit(raw):
    output = bytearray()
    for start in range(0, len(raw), 7):
        group = raw[start:start + 7]
        mask = sum(((v >> 7) & 1) << (6 - bit) for bit, v in enumerate(group))
        output.append(mask)
        output.extend(v & 127 for v in group)
    return bytes(output)


def firmware_packet(frame):
    if frame[:4] != bytes.fromhex('43 00 7f 1c') or frame[6:10] != bytes.fromhex('03 50 00 01'):
        raise ValueError('Yamaha packet header mismatch')
    if frame[-1] != 0xf7:
        raise ValueError('missing SysEx terminator')
    if ((frame[4] << 7) | frame[5]) != len(frame) - 8:
        raise ValueError('Yamaha packet length mismatch')
    length = (frame[12] << 7) | frame[13]
    if 14 + length > len(frame) - 2:
        raise ValueError('Yamaha payload overflow')
    if sum(frame[6:-1]) & 127:
        raise ValueError('Yamaha checksum mismatch')
    encoded = frame[14:14 + length]
    raw = unpack_7bit(encoded)
    canonical = bytearray(pack_7bit(raw))
    if len(encoded) % 8:
        last = len(encoded) - len(encoded) % 8
        used_mask = sum(1 << (6 - bit) for bit in range(len(encoded) - last - 1))
        canonical[last] |= encoded[last] & ~used_mask
    if canonical != encoded:
        raise ValueError('noncanonical MIDI packing')
    return raw


def reconstruct(dat):
    events = sysex_events(dat)
    if len(events) != 139:
        raise ValueError('Yamaha event count mismatch')
    chunks = [firmware_packet(dat[start:start + length]) for start, length, _ in events[1:]]
    return events, chunks, b''.join(chunks)


def finalize_checksums(image):
    image[-8:-4] = sampled_lanes(image)
    image[-4] = sum(image[-8:-4]) & 255
    image[-2] = (-sum(image[:-2])) & 255


def repack_dat(source, events, chunks, rom):
    """Replace changed packet payloads and keep the original MIDI framing."""
    result = bytearray(source)
    cursor = 0
    changed = []
    for index, ((start, length, _), old_chunk) in enumerate(zip(events[1:], chunks), 1):
        chunk = rom[cursor:cursor + len(old_chunk)]
        cursor += len(old_chunk)
        if chunk == old_chunk:
            continue

        frame = bytearray(source[start:start + length])
        encoded_length = (frame[12] << 7) | frame[13]
        encoded = pack_7bit(chunk)
        if len(encoded) != encoded_length:
            raise ValueError(f"Unexpected encoded length in packet {index}")
        frame[14:14 + encoded_length] = encoded
        frame[-2] = (-sum(frame[6:-2])) & 127
        result[start:start + length] = frame
        changed.append(index)
    if cursor != len(rom):
        raise ValueError("ROM size does not match the updater packet layout")
    return bytes(result), changed
