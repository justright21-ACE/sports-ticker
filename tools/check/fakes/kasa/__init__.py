"""Stand-in for python-kasa, for tools/check/hub_smoke.py: every light and plug answers instantly and remembers its state."""
import asyncio

SENT = []                                   # every command any device got: (ip, what, args)
DOWN = set()                                # (Dec 28) addresses nothing answers at (a light that moved away)
MOVED = {}                                  # new address: the hardware address of the light now there


class Credentials:
    def __init__(self, *a, **k):
        pass


class Module:
    Light = 'Light'


class _Light:
    def __init__(self, dev):
        self.dev = dev
        self.hsv = (0, 0, 100)
        self.brightness = 100
        self.has_feature = lambda *a, **k: True

    async def set_hsv(self, h, s, v, transition=None):
        self.hsv = (h, s, v)
        SENT.append((self.dev.host, 'hsv', (h, s, v)))

    async def set_brightness(self, b, transition=None):
        self.brightness = b
        SENT.append((self.dev.host, 'bri', b))

    async def set_color_temp(self, *a, **k):
        SENT.append((self.dev.host, 'temp', a))


class _Dev:
    def __init__(self, host):
        self.host = host
        self.alias = 'Fake ' + host
        self.model = 'KP115' if host.endswith('.24') else 'KL125'
        self._on = True
        self.modules = {} if self.model == 'KP115' else {Module.Light: _Light(self)}
        self.rssi = -55
        self.hw_info = {}
        self.mac = MOVED.get(host) or '50:91:E3:00:00:%02X' % int(host.split('.')[-1])

    @property
    def is_on(self):
        return self._on

    async def update(self):
        await asyncio.sleep(0)

    async def turn_on(self, **k):
        self._on = True
        SENT.append((self.host, 'on', None))

    async def turn_off(self, **k):
        self._on = False
        SENT.append((self.host, 'off', None))

    async def disconnect(self):
        pass


class Discover:
    @staticmethod
    async def discover_single(ip, credentials=None, discovery_timeout=5, **k):
        if ip in DOWN:
            raise TimeoutError('no answer from ' + ip)
        return _Dev(ip)

    @staticmethod
    async def discover(**k):
        return {ip: _Dev(ip) for ip in MOVED}
