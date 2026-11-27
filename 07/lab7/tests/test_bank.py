"""实验 7：这些测试当前会失败——这正是你的缺陷来源。

任务：不要改断言让它们变绿。把失败整理成 3 张规范缺陷单。
"""
import pytest

from app.bank import Bank, BankError


@pytest.fixture
def bank():
    b = Bank()
    b.open_account("A", 100.0)
    b.open_account("B", 50.0)
    return b


def test_deposit_rounding(bank):
    bank.deposit("A", 0.005)
    assert bank.accounts["A"]["balance"] == 100.01     # 期望四舍五入到分


def test_minimum_balance(bank):
    with pytest.raises(BankError) as e:
        bank.withdraw("A", 95.0)                        # 100-95=5 < 最低余额 10
    assert e.value.code == "E_NO_BALANCE"


def test_transfer_to_frozen_account(bank):
    bank.freeze("B")
    with pytest.raises(BankError) as e:
        bank.transfer("A", "B", 10.0)
    assert e.value.code == "E_FROZEN"


def test_freeze_writes_audit_txn(bank):
    bank.freeze("A")
    assert any(t["type"] == "freeze" for t in bank.statement("A"))


def test_seq_unique(bank):
    bank.deposit("A", 1.0)
    bank.deposit("B", 1.0)
    seqs = [t["seq"] for t in bank.txns]
    assert len(seqs) == len(set(seqs))
