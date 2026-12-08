"""实验 7 被测代码（defect 版：这个版本里有缺陷，数量不告诉你）

账户与转账，规则见 SPEC.md。当前实现**故意**偏离规格。
不要修改本文件来让测试通过；正确做法是写缺陷单，然后在 fix/ 分支里改。
"""
from decimal import Decimal, ROUND_HALF_UP

class BankError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


class Bank:
    def __init__(self):
        self.accounts = {}
        self.txns = []
        self._seq = 0

    def open_account(self, acc_id, balance=0.0):
        if acc_id in self.accounts:
            raise BankError("E_DUP_ACCOUNT")
        if balance < 0:
            raise BankError("E_AMOUNT")
        self.accounts[acc_id] = {"balance": float(balance), "frozen": False}
        return self.accounts[acc_id]

    def deposit(self, acc_id, amount):
        acc = self._get(acc_id)
        if amount <= 0:
            raise BankError("E_AMOUNT")

        balance = Decimal(str(acc["balance"]))
        deposit_amount = Decimal(str(amount))

        acc["balance"] = float(
            (balance + deposit_amount).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )
        )

        self._log("deposit", acc_id, amount)
        return acc["balance"]
    def withdraw(self, acc_id, amount):
        acc = self._get(acc_id)
        if amount <= 0:
            raise BankError("E_AMOUNT")
        if acc["frozen"]:
            raise BankError("E_FROZEN")
        if acc["balance"] - amount < 0:
            raise BankError("E_NO_BALANCE")
        acc["balance"] -= amount
        self._log("withdraw", acc_id, amount)
        return acc["balance"]

    def transfer(self, src, dst, amount):
        if src == dst:
            raise BankError("E_SAME_ACCOUNT")
        if amount <= 0:
            raise BankError("E_AMOUNT")
        s = self._get(src)
        d = self._get(dst)
        if s["frozen"]:
            raise BankError("E_FROZEN")
        if s["balance"] < amount:
            raise BankError("E_NO_BALANCE")
        s["balance"] -= amount
        d["balance"] += amount
        self._log("transfer", src, amount, dst)
        return {"src": s["balance"], "dst": d["balance"]}

    def freeze(self, acc_id):
        acc = self._get(acc_id)
        acc["frozen"] = True
        return acc

    def statement(self, acc_id):
        self._get(acc_id)
        return [t for t in self.txns if t["acc"] == acc_id]

    # ---- internal ----
    def _get(self, acc_id):
        if acc_id not in self.accounts:
            raise BankError("E_NO_ACCOUNT")
        return self.accounts[acc_id]

    def _log(self, kind, acc, amount, other=None):
        self._seq += 1
        t = {"seq": self._seq, "type": kind, "acc": acc, "amount": amount}
        if other:
            t["other"] = other
        self.txns.append(t)
