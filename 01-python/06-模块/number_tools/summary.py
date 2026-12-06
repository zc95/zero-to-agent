"""Summarize a series imported from the same package."""

# fib2：导入返回斐波那契数列的练习函数。
from .series import fib2


def fib_sum(limit):
    """Return the sum of Fibonacci numbers below limit."""
    return sum(fib2(limit))
