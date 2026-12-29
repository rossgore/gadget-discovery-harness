"""Check the draft contracts and MQTT entries against a real Mosquitto broker.

This is a check on the draft, not the discovery harness. It uses only the
Python standard library.

    MOSQUITTO=/path/to/mosquitto python3 check_draft.py [repetitions]

It writes mqtt/observations.json.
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
CONFIG = 'listener {} 127.0.0.1\nallow_anonymous true\npersistence false\n'
CLEAN_DISCONNECT = b'\xe0\x00'


def text(s):
    s = s.encode() if isinstance(s, str) else s
    return struct.pack('!H', len(s)) + s


def varlen(n):
    out = bytearray()
    while True:
        b, n = n % 128, n // 128
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


class Client:
    """A small MQTT client. `expiry` or `delay` selects MQTT 5."""

    def __init__(self, port, ident, will=None, clean=True, v5=False, expiry=0, delay=0):
        self.v5 = v5
        self.sock = socket.create_connection(('127.0.0.1', port), timeout=5)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        flags = 2 if clean else 0
        props = varlen(5) + b'\x11' + struct.pack('!I', expiry) if v5 else b''
        body = text(ident)
        if will:
            flags |= 0x24                                     # will flag, will retain
            if v5:
                body += varlen(5) + b'\x18' + struct.pack('!I', delay)
            body += text(will[0]) + text(will[1])
        self.send(0x10, text('MQTT') + bytes((5 if v5 else 4, flags)) +
                  struct.pack('!H', 60) + props + body)
        kind, data = self.packet()                            # CONNACK is the completion signal
        if kind != 0x20 or data[1]:
            raise RuntimeError(f'connection refused: {data!r}')

    def send(self, header, body=b''):
        self.sock.sendall(bytes((header,)) + varlen(len(body)) + body)

    def exact(self, n):
        data = b''
        while len(data) < n:
            chunk = self.sock.recv(n - len(data))
            if not chunk:
                raise ConnectionError('closed by broker')
            data += chunk
        return data

    def packet(self):
        header, n, shift = self.exact(1)[0], 0, 0
        while True:
            b = self.exact(1)[0]
            n |= (b & 127) << shift
            shift += 7
            if not b & 128:
                return header & 0xF0, self.exact(n)

    def until(self, wanted):
        """Collect QoS 0 and QoS 1 messages until a packet kind arrives."""
        found = []
        while True:
            header, n, shift = self.exact(1)[0], 0, 0
            while True:
                b = self.exact(1)[0]
                n |= (b & 127) << shift
                shift += 7
                if not b & 128:
                    break
            data = self.exact(n)
            if header & 0xF0 == wanted:
                return found
            if header & 0xF0 == 0x30:
                size = struct.unpack('!H', data[:2])[0]
                rest = data[2 + size:]
                if header & 6:
                    self.send(0x40, rest[:2])
                    rest = rest[2:]
                found.append((data[2:2 + size].decode(), rest.decode()))

    def subscribe(self, topic, qos=0):
        self.send(0x82, b'\x00\x01' + text(topic) + bytes((qos,)))
        return self.until(0x90)

    def publish(self, topic, value, qos=0):
        self.send(0x32 if qos else 0x30, text(topic) + (b'\x00\x02' if qos else b'') + value.encode())
        if qos:
            self.until(0x40)

    def ping(self):
        self.send(0xC0)
        return self.until(0xD0)

    def leave(self):
        try:
            self.sock.sendall(CLEAN_DISCONNECT)
        except OSError:
            pass
        self.sock.close()


COUNT = 0


def fresh():
    global COUNT
    COUNT += 1
    return f'x{COUNT}'


class Takeover:
    """Adapter: the four bound entries. One connection ID is slot plus key."""

    def __init__(self, port, arm_clean=True, present_clean=True):
        self.port, self.p, self.held = port, fresh(), {}
        self.arm_clean, self.present_clean = arm_clean, present_clean
        self.writes = 0

    def ident(self, slot, key):
        return f'{self.p}/{slot}/{key}'

    def arm(self, slot, key, cell, value):
        self.held[slot] = Client(self.port, self.ident(slot, key), (f'{self.p}/cell/{cell}', value),
                                 self.arm_clean)

    def present(self, slot, key):
        Client(self.port, self.ident(slot, key), clean=self.present_clean).leave()

    def settle(self, slot, key):
        Client(self.port, self.ident(slot, key), clean=True).leave()

    def release(self, slot):
        """DISCONNECT has no reply. The broker closing the socket is the signal."""
        held = self.held[slot]
        try:
            held.sock.sendall(CLEAN_DISCONNECT)
            while held.sock.recv(64):
                pass
        except OSError:
            pass                                              # a takeover closed it earlier
        held.sock.close()

    def write(self, cell, value):
        self.writes += 1
        slot = f'w{self.writes}'
        self.arm(slot, 'k', cell, value)
        Client(self.port, self.ident(slot, 'k'), clean=True).leave()

    def read(self, cell):
        reader = Client(self.port, self.p + '/reader')
        found = reader.subscribe(f'{self.p}/cell/{cell}') + reader.ping()
        reader.leave()
        return found[-1][1] if found else None

    def close(self):
        for held in self.held.values():
            held.leave()


class OfflineQueue(Takeover):
    """Adapter: topic matching into the queue of an offline persistent session."""

    def __init__(self, port):
        super().__init__(port)
        self.order = []

    def arm(self, slot, key, cell, value):
        c = Client(self.port, f'{self.p}/{slot}', clean=False)
        c.subscribe(f'{self.p}/{slot}/{key}', qos=1)
        c.leave()
        self.order.append((slot, cell, value))

    def present(self, slot, key):
        c = Client(self.port, self.p + '/worker')
        # The value travels with the presenter, because a subscription holds no value.
        value = next(v for s, _, v in self.order if s == slot)
        c.publish(f'{self.p}/{slot}/{key}', value, qos=1)
        c.leave()

    def read(self, cell):
        """Resume each slot in the order it was armed. The last message seen wins."""
        last = None
        for slot, target, _ in self.order:
            if target == cell:
                c = Client(self.port, f'{self.p}/{slot}', clean=False)
                for _, value in c.ping():
                    last = value
                c.leave()
        return last


class SharedQueue(OfflineQueue):
    """Adapter: as above, with one offline session per cell instead of per slot."""

    def arm(self, slot, key, cell, value):
        c = Client(self.port, f'{self.p}/cell/{cell}', clean=False)
        c.subscribe(f'{self.p}/{slot}/{key}', qos=1)
        c.leave()
        self.order.append((slot, cell, value))

    def read(self, cell):
        c = Client(self.port, f'{self.p}/cell/{cell}', clean=False)
        found = c.ping()
        c.leave()
        return found[-1][1] if found else None


def run_case(adapter, case):
    seen = {}
    try:
        for verb, *args in case['steps']:
            out = getattr(adapter, verb)(*args)
            if verb == 'read':
                seen[args[0]] = out
    finally:
        adapter.close()
    return seen


def contract(port, repetitions, make, contract_id, book):
    rows = {}
    for case in book[contract_id]['cases']:
        ok = sum(run_case(make(port), case) == case['expect'] for _ in range(repetitions))
        rows[case['id']] = f'{ok}/{repetitions}'
    return rows


def visible(port, topic):
    r = Client(port, fresh())
    n = len(r.subscribe(topic) + r.ping())
    r.leave()
    return n > 0


def takeover_table(port, repetitions):
    """How often the old will is published, for each pair of session modes."""
    out = {}
    for v5 in (False, True):
        for old in (True, False):
            for new in (True, False):
                hits = 0
                for _ in range(repetitions):
                    p = fresh()
                    held = Client(port, p, (p + '/w', '1'), old, v5, 0 if old else 3600)
                    Client(port, p, None, new, v5, 0 if new else 3600).leave()
                    hits += visible(port, p + '/w')
                    held.sock.close()
                name = f"MQTT {'5' if v5 else '3.1.1'}, old {'clean' if old else 'persistent'}, new {'clean' if new else 'persistent'}"
                out[name] = f'{hits}/{repetitions}'
    return out


def delayed_will(port, repetitions):
    """MQTT 5, Will Delay Interval of one hour, persistent old session."""
    out = {'resume': 0, 'clean-start-takeover': 0, 'disconnect-0x04-expiry-0': 0}
    for _ in range(repetitions):
        for how in out:
            p = fresh()
            held = Client(port, p, (p + '/w', '1'), True, True, 3600, 3600)
            if how == 'disconnect-0x04-expiry-0':
                held.send(0xE0, b'\x04\x05\x11' + struct.pack('!I', 0))
                try:
                    held.exact(1)
                except ConnectionError:
                    pass                                      # the broker has closed the socket
            else:
                Client(port, p, None, how != 'resume', True, 3600 if how == 'resume' else 0).leave()
            out[how] += visible(port, p + '/w')
            held.sock.close()
    return {k: f'{v}/{repetitions}' for k, v in out.items()}


def network_loss(port, repetitions):
    """Drop the socket, then look at once. The dropper gets no completion signal."""
    early = later = 0
    for _ in range(repetitions):
        p = fresh()
        reader = Client(port, p + '/r')
        held = Client(port, p + '/h', (p + '/w', '1'))
        held.sock.close()
        early += bool(reader.subscribe(p + '/w') + reader.ping())
        time.sleep(.05)
        later += visible(port, p + '/w')
        reader.leave()
    return {'visible-at-once': f'{early}/{repetitions}', 'visible-after-50-ms': f'{later}/{repetitions}'}


def shared(port, repetitions):
    """Nine messages to a shared group of three members."""
    seen = {}
    for _ in range(repetitions):
        p = fresh()
        members = [Client(port, f'{p}/{i}') for i in range(3)]
        for m in members:
            m.subscribe(f'$share/g/{p}/t')
        sender = Client(port, p + '/s')
        for i in range(9):
            sender.publish(p + '/t', str(i))
        sender.ping()
        got = {v: i for i, m in enumerate(members) for _, v in m.ping()}
        order = ''.join('ABC'[got[str(i)]] for i in range(9))
        seen[order] = seen.get(order, 0) + 1
        for m in members + [sender]:
            m.leave()
    return seen


def main():
    repetitions = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    book = {c['id']: c for c in json.loads((HERE / 'contracts.json').read_text())['contracts']}
    with TemporaryDirectory() as folder:
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0))
            port = s.getsockname()[1]
        conf = Path(folder) / 'm.conf'
        conf.write_text(CONFIG.format(port))
        server = subprocess.Popen([os.environ.get('MOSQUITTO', 'mosquitto'), '-c', str(conf)],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(200):
                try:
                    Client(port, 'ready').leave()
                    break
                except OSError:
                    time.sleep(.05)
            c = Client(port, 'version')
            version = c.subscribe('$SYS/broker/version') + c.ping()
            c.leave()
            started = time.perf_counter()
            clean = Takeover
            persistent = lambda q: Takeover(q, False, False)
            do = lambda make, name: contract(port, repetitions, make, name, book)
            result = {
                'broker': version[0][1] if version else 'unknown',
                'repetitions': repetitions,
                'contract_cases': {
                    'MQTT-RETAINED-WILL': {'MEMORY_CELL': do(clean, 'MEMORY_CELL')},
                    'MQTT-WILL-ON-CLEAN-TAKEOVER': {'SELECT_ON_EQUAL': do(clean, 'SELECT_ON_EQUAL'),
                                                    'ORDERED_EFFECTS': do(clean, 'ORDERED_EFFECTS')},
                    'MQTT-WILL-DISCARD-ON-PERSISTENT-TAKEOVER': {
                        'SUPPRESS_ON_EQUAL': do(persistent, 'SUPPRESS_ON_EQUAL')},
                    'MQTT-CLEAN-DISCONNECT-DISCARDS-WILL': {'RELEASE': do(clean, 'RELEASE')},
                    'MQTT-TOPIC-MATCHING, one queue per slot': {
                        'SELECT_ON_EQUAL': do(OfflineQueue, 'SELECT_ON_EQUAL'),
                        'ORDERED_EFFECTS': do(OfflineQueue, 'ORDERED_EFFECTS')},
                    'MQTT-TOPIC-MATCHING, one queue per cell': {
                        'SELECT_ON_EQUAL': do(SharedQueue, 'SELECT_ON_EQUAL'),
                        'ORDERED_EFFECTS': do(SharedQueue, 'ORDERED_EFFECTS')},
                },
                'negative_control': {
                    'clean sessions against SUPPRESS_ON_EQUAL': do(clean, 'SUPPRESS_ON_EQUAL'),
                    'persistent sessions against SELECT_ON_EQUAL': do(persistent, 'SELECT_ON_EQUAL')},
                'will_published_on_takeover': takeover_table(port, repetitions),
                'delayed_will_published': delayed_will(port, repetitions),
                'will_on_network_loss': network_loss(port, repetitions),
                'shared_subscription_orders': shared(port, repetitions),
            }
            result['seconds'] = round(time.perf_counter() - started, 1)
        finally:
            server.terminate()
            server.wait()
    (HERE / 'mqtt/observations.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
