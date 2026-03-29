#!/usr/bin/env python3
"""Dependency Injection Container - Register, resolve, and manage service lifecycles."""
import sys, inspect
from collections import OrderedDict

class Container:
    def __init__(self):
        self._registry = {}; self._singletons = {}; self._scoped = {}
    def register(self, name, factory, lifetime="transient"):
        self._registry[name] = {"factory": factory, "lifetime": lifetime}
    def resolve(self, name):
        if name not in self._registry: raise KeyError(f"Service '{name}' not registered")
        entry = self._registry[name]
        if entry["lifetime"] == "singleton":
            if name not in self._singletons:
                self._singletons[name] = self._create(name, entry)
            return self._singletons[name]
        if entry["lifetime"] == "scoped":
            if name not in self._scoped:
                self._scoped[name] = self._create(name, entry)
            return self._scoped[name]
        return self._create(name, entry)
    def _create(self, name, entry):
        factory = entry["factory"]
        sig = inspect.signature(factory)
        deps = {}
        for param in sig.parameters:
            if param in self._registry:
                deps[param] = self.resolve(param)
        return factory(**deps)
    def new_scope(self):
        self._scoped = {}
    def dump(self):
        for name, entry in self._registry.items():
            cached = name in self._singletons or name in self._scoped
            print(f"  {name}: {entry['lifetime']}{' (cached)' if cached else ''}")

def main():
    c = Container()
    c.register("config", lambda: {"db": "sqlite:///app.db", "debug": True}, "singleton")
    c.register("db", lambda config: type("DB", (), {"url": config["db"], "__repr__": lambda s: f"DB({s.url})"})(), "singleton")
    c.register("logger", lambda config: type("Logger", (), {"debug": config["debug"], "__repr__": lambda s: f"Logger(debug={s.debug})"})(), "transient")
    c.register("service", lambda db, logger: type("Svc", (), {"db": db, "log": logger, "__repr__": lambda s: f"Service(db={s.db}, log={s.log})"})(), "scoped")
    print("=== DI Container Demo ===\n")
    print("Registry:"); c.dump()
    svc = c.resolve("service")
    print(f"\nResolved: {svc}")
    svc2 = c.resolve("service")
    print(f"Same scope: {svc is svc2}")
    c.new_scope()
    svc3 = c.resolve("service")
    print(f"New scope: {svc is svc3}")

if __name__ == "__main__":
    main()
