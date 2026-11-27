"""三层小系统：A(入口) -> B(业务) -> C(工具)

第 3 课时用三种集成策略各跑一次，比较"问题最早在哪一层被暴露"。
"""


class ModuleC:
    def parse_qty(self, text):
        try:
            n = int(text)
        except (TypeError, ValueError):
            return None
        if n < 0:
            return None
        return n


class ModuleB:
    def __init__(self, c=None):
        self.c = c or ModuleC()

    def build_line(self, sku, qty_text):
        qty = self.c.parse_qty(qty_text)
        if qty is None:
            raise ValueError("bad qty")
        if qty <= 0:
            raise ValueError("qty must be > 0")
        return "%s x %d" % (sku, qty)


class ModuleA:
    def __init__(self, b=None):
        self.b = b or ModuleB()

    def submit(self, sku, qty_text):
        return {"line": self.b.build_line(sku, qty_text)}
