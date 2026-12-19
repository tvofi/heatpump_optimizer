class FakeState:
    def __init__(self, s, attributes=None): self.state = s; self.attributes = attributes or {}
class _States(dict):
    def set(self, k, v): self[k] = v
class FakeHass:
    def __init__(self): self.states = _States()
class FakeEntry:
    def __init__(self, data=None): self.data = data or {}; self.options = {}
class FakeCoordinator:
    def __init__(self, data): self.data = data
