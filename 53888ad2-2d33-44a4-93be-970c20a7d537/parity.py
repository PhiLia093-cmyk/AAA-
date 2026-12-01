"""ASCII 编码与奇偶校验的底层计算逻辑。

数据帧格式：b6 b5 b4 b3 b2 b1 b0 P
- b6...b0 为 7 位 ASCII 数据，b6 为最高位
- P 为奇偶校验位，放在数据位之后

界面演示见 index.html，本模块与其计算规则保持一致。
"""

DATA_WIDTH = 7


def char_to_ascii(ch):
    """把单个字符转换为 ASCII 码（0-127）。"""
    if not isinstance(ch, str) or len(ch) != 1:
        raise ValueError("请提供且仅提供一个字符")
    code = ord(ch)
    if code > 127:
        raise ValueError(f"字符 {ch!r} 的编码 {code} 超出 ASCII 范围 0-127")
    return code


def to_bits(value, width=DATA_WIDTH):
    """把非负整数转换为定长二进制位列表。"""
    if value < 0:
        raise ValueError("数值不能为负")
    if value >= 1 << width:
        raise ValueError(f"数值 {value} 超出 {width} 位可表示范围")
    return [int(bit) for bit in format(value, f"0{width}b")]


def calc_parity(bits, mode="even"):
    """根据数据位中 1 的个数计算校验位。

    even：使整帧 1 的总数为偶数
    odd ：使整帧 1 的总数为奇数
    """
    if mode not in ("even", "odd"):
        raise ValueError("校验方式只能是 even 或 odd")
    ones = sum(bits)
    if mode == "even":
        return ones % 2
    return 1 - ones % 2


def build_frame(ch, mode="even"):
    """生成发送用的 8 位数据帧，返回 (数据位, 校验位, 帧)。"""
    data = to_bits(char_to_ascii(ch))
    parity = calc_parity(data, mode)
    return data, parity, data + [parity]


def check_frame(frame, mode="even"):
    """接收端检查整帧奇偶性，返回 (是否通过, 1 的个数)。"""
    if len(frame) != DATA_WIDTH + 1:
        raise ValueError("数据帧长度应为 8 位")
    if mode not in ("even", "odd"):
        raise ValueError("校验方式只能是 even 或 odd")
    ones = sum(frame)
    valid = ones % 2 == 0 if mode == "even" else ones % 2 == 1
    return valid, ones


def flip_bit(frame, index):
    """返回把第 index 位取反后的新帧（0 为最高位 b6，7 为校验位 P）。"""
    if not 0 <= index < len(frame):
        raise ValueError("位序号越界")
    result = list(frame)
    result[index] ^= 1
    return result


def decode_frame(frame):
    """去掉校验位，还原 (字符, 十进制码)。"""
    code = int("".join(str(bit) for bit in frame[:DATA_WIDTH]), 2)
    return chr(code), code


def bit_name(index):
    """返回位序号对应的名称。"""
    return "P" if index == DATA_WIDTH else f"b{DATA_WIDTH - 1 - index}"


def frame_text(frame):
    """把位列表拼成字符串，未收到的位显示为点号。"""
    return "".join("·" if bit is None else str(bit) for bit in frame)


def describe_transmission(frame):
    """生成逐位发送表格，返回 (表头, 行列表)。"""
    received = [None] * len(frame)
    rows = []
    for index, bit in enumerate(frame):
        received[index] = bit
        rows.append((index + 1, bit_name(index), bit, frame_text(received)))
    return ("发送次序", "位名称", "发送位", "接收端当前内容"), rows


def report(ch, mode, flip_index=None):
    """打印一个完整收发场景，返回接收端检查结果。"""
    mode_name = "偶校验" if mode == "even" else "奇校验"
    data, parity, frame = build_frame(ch, mode)
    print(f"字符：{ch}    十进制：{ord(ch)}    数据位：{''.join(map(str, data))}")
    print(f"校验方式：{mode_name}    数据中 1 的数量：{sum(data)}    校验位 P：{parity}")
    print(f"发送帧：{''.join(map(str, frame))}")

    header, rows = describe_transmission(frame)
    print(" | ".join(header))
    for row in rows:
        print(" | ".join(map(str, row)))

    received = frame if flip_index is None else flip_bit(frame, flip_index)
    if flip_index is not None:
        print(f"模拟错误：第 {bit_name(flip_index)} 位翻转")
        print(f"发送帧：{''.join(map(str, frame))}")
        print(f"接收帧：{''.join(map(str, received))}")

    valid, ones = check_frame(received, mode)
    if valid:
        restored, code = decode_frame(received)
        print(f"收到 1 的数量：{ones}    检查结果：通过    还原字符：{restored}（{code}）")
    else:
        print(f"收到 1 的数量：{ones}    检查结果：未通过，检测到传输错误")
    print("-" * 46)
    return valid, received


def main():
    print("=" * 46)
    print("场景一：偶校验，数据未变化")
    print("=" * 46)
    report("A", "even")

    print("=" * 46)
    print("场景二：奇校验，数据未变化")
    print("=" * 46)
    report("A", "odd")

    print("=" * 46)
    print("场景三：偶校验，b6 位翻转")
    print("=" * 46)
    report("A", "even", flip_index=0)


if __name__ == "__main__":
    main()
