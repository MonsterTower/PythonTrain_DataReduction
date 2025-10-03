def encode_preprocessed(mass, intensity):
    mass_i = int(round(mass * 100))
    intensity_i = int(round(intensity * 10000))
    packed = mass_i * 1000 + intensity_i
    byte_len = (packed.bit_length() + 7) // 8
    return packed.to_bytes(byte_len, "big")

def decode_preprocessed(data: bytes):
    packed = int.from_bytes(data, "big")
    mass_i, intensity_i = divmod(packed, 1000)
    return mass_i / 100.0, intensity_i / 10000.0

def encode_raw(mass, intensity):
    mass_i = int(round(mass * 100))
    intensity_i = int(intensity)
    packed = mass_i * (10**10) + intensity_i
    byte_len = (packed.bit_length() + 7) // 8
    return packed.to_bytes(byte_len, "big")

def decode_raw(data: bytes):
    packed = int.from_bytes(data, "big")
    mass_i, intensity_i = divmod(packed, 10**10)
    return mass_i / 100.0, intensity_i

if __name__ == "__main__":
    preprocessed_data = (2000.39786581554,0.000118745851404571)
    b_pre = encode_preprocessed(preprocessed_data[0],preprocessed_data[1])
    print("preprocessed 原数据：", preprocessed_data)
    print("preprocessed 存储 (bytes):", b_pre.hex())
    print("preprocessed 还原:", decode_preprocessed(b_pre))
    raw_data = (20273.9642971882, 1073741864)
    b_raw = encode_raw(raw_data[0], raw_data[1])
    print("raw 原数据：", raw_data)
    print("raw 存储 (bytes):", b_raw.hex())
    print("raw 还原:", decode_raw(b_raw))

