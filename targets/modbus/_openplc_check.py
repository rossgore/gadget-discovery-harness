"""Check the frozen gadget contracts and Modbus probes against OpenPLC Runtime v4.4.1.

Uses only the Python standard library (raw Modbus TCP over a loopback socket).
Starts the real OpenPLC Runtime v4.4.1 binary with an empty control program
and writes modbus/observations.json.

    OPENPLC_DIR=/tmp/openplc-runtime OPENPLC_VENV=/tmp/mb_venv python3 check_modbus.py [repetitions]
"""
import json
import os
from pathlib import Path
import socket
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).parent


class ModbusTCP:
    """Minimal Modbus TCP client using raw MBAP + PDU framing."""

    def __init__(self, host, port, timeout=2.0):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.tx = 0

    def exact(self, n):
        buf = b''
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise ConnectionError('closed by server')
            buf += chunk
        return buf

    def request(self, pdu, unit_id=1):
        self.tx = (self.tx + 1) & 0xFFFF
        mbap = struct.pack('!HHHB', self.tx, 0, len(pdu) + 1, unit_id)
        self.sock.sendall(mbap + pdu)
        hdr = self.exact(7)
        tx, proto, length, uid = struct.unpack('!HHHB', hdr)
        body = self.exact(length - 1)
        return body[0], body[1:]

    def read_coils(self, addr, count, unit_id=1):
        fc, data = self.request(struct.pack('!BHH', 1, addr, count), unit_id)
        if fc & 0x80:
            return ('exc', data[0])
        raw = data[1:]
        return [(raw[i // 8] >> (i % 8)) & 1 for i in range(count)]

    def read_discrete_inputs(self, addr, count, unit_id=1):
        fc, data = self.request(struct.pack('!BHH', 2, addr, count), unit_id)
        if fc & 0x80:
            return ('exc', data[0])
        raw = data[1:]
        return [(raw[i // 8] >> (i % 8)) & 1 for i in range(count)]

    def read_holding(self, addr, count, unit_id=1):
        fc, data = self.request(struct.pack('!BHH', 3, addr, count), unit_id)
        if fc & 0x80:
            return ('exc', data[0])
        return list(struct.unpack('!' + 'H' * (data[0] // 2), data[1:]))

    def read_input_regs(self, addr, count, unit_id=1):
        fc, data = self.request(struct.pack('!BHH', 4, addr, count), unit_id)
        if fc & 0x80:
            return ('exc', data[0])
        return list(struct.unpack('!' + 'H' * (data[0] // 2), data[1:]))

    def write_register(self, addr, value, unit_id=1):
        fc, data = self.request(struct.pack('!BHH', 6, addr, value & 0xFFFF), unit_id)
        if fc & 0x80:
            return ('exc', data[0])
        return struct.unpack('!HH', data)

    def write_multiple_coils(self, addr, bits, unit_id=1):
        nbytes = (len(bits) + 7) // 8
        buf = bytearray(nbytes)
        for i, b in enumerate(bits):
            if b:
                buf[i // 8] |= 1 << (i % 8)
        pdu = struct.pack('!BHHB', 15, addr, len(bits), nbytes) + bytes(buf)
        fc, data = self.request(pdu, unit_id)
        if fc & 0x80:
            return ('exc', data[0])
        return struct.unpack('!HH', data)

    def mask_write_register(self, addr, and_mask, or_mask, unit_id=1):
        fc, data = self.request(struct.pack('!BHHH', 22, addr, and_mask, or_mask), unit_id)
        if fc & 0x80:
            return ('exc', data[0])
        return struct.unpack('!HHH', data)

    def read_write_multiple(self, r_addr, r_count, w_addr, values, unit_id=1):
        pdu = struct.pack('!BHHHHB', 23, r_addr, r_count, w_addr, len(values), 2 * len(values))
        pdu += struct.pack('!' + 'H' * len(values), *values)
        fc, data = self.request(pdu, unit_id)
        if fc & 0x80:
            return ('exc', data[0])
        return list(struct.unpack('!' + 'H' * (data[0] // 2), data[1:]))

    def read_fifo_queue(self, addr, unit_id=1):
        fc, data = self.request(struct.pack('!BH', 24, addr), unit_id)
        if fc & 0x80:
            return ('exc', data[0])
        byte_count, fifo_count = struct.unpack('!HH', data[:4])
        regs = list(struct.unpack('!' + 'H' * ((len(data) - 4) // 2), data[4:]))
        return {'byte_count': byte_count, 'fifo_count_field': fifo_count, 'values': regs}

    def close(self):
        self.sock.close()


class HoldingRegAdapter:
    """MEMORY_CELL adapter over %QW or %MD holding registers.

    Encodes written byte v as 0x0100 | v so 0 represents unwritten (null).
    """

    def __init__(self, client, base_addr):
        self.client = client
        self.base = base_addr
        self.cells = {'c1': base_addr, 'c2': base_addr + 1}
        for addr in self.cells.values():
            self.client.write_register(addr, 0)

    def write(self, cell, value):
        self.client.write_register(self.cells[cell], 0x0100 | int(value))

    def read(self, cell):
        val = self.client.read_holding(self.cells[cell], 1)[0]
        return None if val == 0 else str(val & 0xFF)


class CoilsAdapter:
    """MEMORY_CELL adapter over %QX coils (9 coils per cell: 1 presence + 8 data bits)."""

    def __init__(self, client, base_addr=0):
        self.client = client
        self.cells = {'c1': base_addr, 'c2': base_addr + 9}
        self.client.write_multiple_coils(base_addr, [0] * 18)

    def write(self, cell, value):
        v = int(value)
        bits = [1] + [(v >> i) & 1 for i in range(8)]
        self.client.write_multiple_coils(self.cells[cell], bits)

    def read(self, cell):
        bits = self.client.read_coils(self.cells[cell], 9)
        if not bits[0]:
            return None
        return str(sum((bits[1 + i] << i) for i in range(8)))


def run_case(adapter, case):
    seen = {}
    for verb, *args in case['steps']:
        out = getattr(adapter, verb)(*args)
        if verb == 'read':
            seen[args[0]] = out
    return seen == case['expect']


def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    openplc_dir = Path(os.environ.get('OPENPLC_DIR', '/tmp/openplc-runtime'))
    venv_dir = Path(os.environ.get('OPENPLC_VENV', '/tmp/mb_venv'))
    book = {c['id']: c for c in json.loads((HERE / 'contracts.json').read_text())['contracts']}

    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        port = s.getsockname()[1]

    # Configure image.conf (format_version=2) for 64 words per register table and 64 bits per coil table
    image_conf = openplc_dir / 'image.conf'
    image_conf.write_text(
        'format_version=2\n'
        'bool_input=64 bits\n'
        'bool_output=64 bits\n'
        'byte_input=64 bytes\n'
        'byte_output=64 bytes\n'
        'int_input=64 words\n'
        'int_output=64 words\n'
        'dint_input=64 dwords\n'
        'dint_output=64 dwords\n'
        'lint_input=64 lwords\n'
        'lint_output=64 lwords\n'
        'int_memory=64 words\n'
        'dint_memory=64 dwords\n'
        'lint_memory=64 lwords\n'
        'bool_memory=64 bits\n'
    )

    with TemporaryDirectory() as tmp:
        cfg = Path(tmp) / 'modbus_slave_config.json'
        cfg.write_text(json.dumps({
            'network_configuration': {'host': '127.0.0.1', 'port': port},
            'buffer_mapping': {
                'holding_registers': {'qw_count': 64, 'mw_count': 64, 'md_count': 64, 'ml_count': 64},
                'coils': {'qx_bits': 64, 'mx_bits': 0},
                'discrete_inputs': {'ix_bits': 64},
                'input_registers': {'iw_count': 64},
            },
        }))
        (openplc_dir / 'plugins.conf').write_text(
            f'modbus_slave,./core/src/drivers/plugins/python/modbus_slave/simple_modbus.py,1,0,{cfg},{venv_dir}\n'
        )
        run_dir = Path('/tmp/openplc-run')
        run_dir.mkdir(exist_ok=True)
        for f in run_dir.glob('*'):
            f.unlink()

        log_path = Path(tmp) / 'plc.log'
        log_file = open(log_path, 'w')
        proc = subprocess.Popen(
            ['./build/plc_main', '--print-logs'],
            cwd=str(openplc_dir),
            stdout=log_file,
            stderr=subprocess.STDOUT,
        )
        try:
            client = None
            for _ in range(200):
                try:
                    client = ModbusTCP('127.0.0.1', port)
                    # Wait until %QW0 responds without connection reset
                    res = client.read_holding(0, 1)
                    if isinstance(res, list):
                        break
                except OSError:
                    time.sleep(0.05)
            if client is None:
                raise RuntimeError('OpenPLC Modbus server did not start:\n' + log_path.read_text())

            started = time.perf_counter()

            # 1. MEMORY_CELL on %QW holding registers (addr 0, 1)
            mc_cases = book['MEMORY_CELL']['cases']
            hr_res = {c['id']: f"{sum(run_case(HoldingRegAdapter(client, 0), c) for _ in range(reps))}/{reps}"
                      for c in mc_cases}

            # 2. MEMORY_CELL on %QX coils (9 coils per cell, addr 0..17)
            co_res = {c['id']: f"{sum(run_case(CoilsAdapter(client, 0), c) for _ in range(reps))}/{reps}"
                      for c in mc_cases}

            # 3. MEMORY_CELL on %MD segmented 32-bit holding registers (two 16-bit halves at addr 128, 129)
            md_res = {c['id']: f"{sum(run_case(HoldingRegAdapter(client, 128), c) for _ in range(reps))}/{reps}"
                      for c in mc_cases}

            # 4. Read-only tables (Discrete Inputs FC 02, Input Registers FC 04)
            ro_ok = 0
            for _ in range(reps):
                client.write_register(0, 0x1234)
                client.write_multiple_coils(0, [1] * 8)
                di = client.read_discrete_inputs(0, 8)
                ir = client.read_input_regs(0, 1)
                if di == [0] * 8 and ir == [0]:
                    ro_ok += 1

            # 5. FC 22 Mask Write Register (Modbus spec example: 0x0012, AND 0x00F2, OR 0x0025 -> 0x0017)
            fc22_ok = 0
            fc22_sample = None
            for _ in range(reps):
                client.write_register(10, 0x0012)
                echo = client.mask_write_register(10, 0x00F2, 0x0025)
                got = client.read_holding(10, 1)
                fc22_sample = {'echo': echo, 'readback': got}
                if echo == (10, 0x00F2, 0x0025) and got == [0x0017]:
                    fc22_ok += 1

            # 6. FC 23 Read/Write Multiple Registers (write before read on same register)
            fc23_ok = 0
            fc23_sample = None
            for _ in range(reps):
                client.write_register(11, 0x0001)
                got = client.read_write_multiple(11, 1, 11, [0x1234])
                fc23_sample = got
                if got == [0x1234]:
                    fc23_ok += 1

            # 7. Unit ID routing (Unit ID 1 succeeds; Unit ID 2 fails)
            uid1_ok = uid2_err = 0
            uid2_sample = None
            for _ in range(reps):
                r1 = client.read_holding(0, 1, unit_id=1)
                if isinstance(r1, list):
                    uid1_ok += 1
                try:
                    c2 = ModbusTCP('127.0.0.1', port, timeout=0.3)
                    r2 = c2.read_holding(0, 1, unit_id=2)
                    c2.close()
                    uid2_sample = r2
                    if isinstance(r2, tuple) and r2[0] == 'exc':
                        uid2_err += 1
                except (TimeoutError, socket.timeout, ConnectionError) as exc:
                    uid2_sample = type(exc).__name__
                    uid2_err += 1

            # 8. Address bounds exception (out-of-range addr 65000 -> Exception 0x02)
            oob_read_ok = oob_write_ok = 0
            for _ in range(reps):
                client.write_register(12, 0x0042)
                er = client.read_holding(65000, 1)
                ew = client.write_register(65000, 0x0099)
                keep = client.read_holding(12, 1)
                if er == ('exc', 2) and keep == [0x0042]:
                    oob_read_ok += 1
                if ew == ('exc', 2) and keep == [0x0042]:
                    oob_write_ok += 1

            # 9. FC 24 Read FIFO Queue (pymodbus dummy stub [0, 1, 2, 3])
            fc24_dummy = 0
            fc24_sample = None
            for _ in range(reps):
                client.write_register(13, 0x7777)
                got = client.read_fifo_queue(13)
                fc24_sample = got
                if isinstance(got, dict) and got['values'] == [0, 1, 2, 3]:
                    fc24_dummy += 1

            client.close()
            elapsed = round(time.perf_counter() - started, 2)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            log_file.close()

    result = {
        'server': 'OpenPLC Runtime v4.4.1 (commit fe0ccceb9540), pymodbus 3.11.2, empty control program',
        'repetitions': reps,
        'seconds': elapsed,
        'contract_cases': {
            'MODBUS-HOLDING-REGISTERS': {'MEMORY_CELL': hr_res},
            'MODBUS-COILS': {'MEMORY_CELL': co_res},
            'MODBUS-SEGMENTED-MULTIWORD-RMW': {'MEMORY_CELL': md_res},
        },
        'probes': {
            'MODBUS-READ-ONLY-TABLES': {
                'di_and_ir_remain_zero_after_writes': f'{ro_ok}/{reps}',
            },
            'MODBUS-MASK-WRITE-REGISTER': {
                'fc22_accepted_and_computes_spec_example': f'{fc22_ok}/{reps}',
                'sample': fc22_sample,
                'combine_bits_runnable': False,
                'reason': 'FC 22 takes one stored register and two client-supplied masks, cannot combine two stored cells without host readback, has no XOR on two stored values, and overwrites the input register.',
            },
            'MODBUS-READ-WRITE-MULTIPLE-REGISTERS': {
                'fc23_accepted_write_before_read': f'{fc23_ok}/{reps}',
                'sample': fc23_sample,
            },
            'MODBUS-UNIT-ID-ROUTING': {
                'unit_id_1_ok': f'{uid1_ok}/{reps}',
                'unit_id_2_rejected': f'{uid2_err}/{reps}',
                'unit_id_2_sample': uid2_sample,
            },
            'MODBUS-ADDRESS-BOUNDS-EXCEPTION': {
                'out_of_range_read_exc_02': f'{oob_read_ok}/{reps}',
                'out_of_range_write_exc_02': f'{oob_write_ok}/{reps}',
            },
            'MODBUS-READ-FIFO-QUEUE': {
                'fc24_returns_hardcoded_dummy_0_1_2_3': f'{fc24_dummy}/{reps}',
                'sample': fc24_sample,
            },
        },
    }
    (HERE / 'modbus/observations.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
