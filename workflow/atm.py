"""Chain of Responsibility: each tray hands out what it can and passes the rest to the next tray."""

from __future__ import annotations


class AtmError(Exception):
    pass


class InsufficientFundsError(AtmError):
    """The ATM holds less money than requested."""


class CannotDispenseError(AtmError):
    """There is enough money, but the amount cannot be made from the notes left."""


class Tray:
    """One handler of the chain: notes of a single denomination."""

    def __init__(self, denomination: int, count: int):
        if denomination <= 0 or count < 0:
            raise ValueError("denomination must be positive and count non-negative")
        self.denomination = denomination
        self.count = count
        self.next: Tray | None = None

    def set_next(self, tray: Tray) -> Tray:
        """Link the next handler and return it (so that a.set_next(b).set_next(c) works)."""
        self.next = tray
        return tray

    def plan(self, amount: int) -> dict[int, int]:
        """Return {denomination: notes} for ``amount`` without touching the counts.

        Take what you can from this tray and pass the rest to ``self.next``.
        Raise CannotDispenseError if the chain cannot make the amount.
        TODO: implement. Then make test_greedy_is_not_enough pass (see the README).
        """
        if amount == 0:
            return {}
        most = min(self.count, amount // self.denomination)
        for take in range(most, -1, -1):
            rest = amount - take * self.denomination
            try:
                if rest == 0:
                    result = {}
                elif self.next is None:
                    raise CannotDispenseError(f"cannot make {rest}")
                else:
                    result = self.next.plan(rest)
            except CannotDispenseError:
                continue
            if take > 0:
                result = {self.denomination: take, **result}
            return result
        raise CannotDispenseError(f"cannot make {amount}")



class ATM:
    """Builds the chain of trays, largest denomination first.

    TODO: implement. withdraw() is all or nothing: on any error no note leaves the ATM.
    """

    def __init__(self, cash: dict[int, int]):
        self._trays = [Tray(d, c) for d, c in sorted(cash.items(), reverse=True)]

        for current, following in zip(self._trays, self._trays[1:]):
            current.set_next(following)
        
        self._head = self._trays[0] if self._trays else None

    @property
    def balance(self) -> int:
        return sum(tray.denomination * tray.count for tray in self._trays)

    def notes(self) -> dict[int, int]:
        return {tray.denomination: tray.count for tray in self._trays}

    def withdraw(self, amount: int) -> dict[int, int]:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self.balance:
            raise InsufficientFundsError(f"the ATM holds only {self.balance}")
        if self._head is None:
            raise CannotDispenseError("the ATM is empty")
        plan = self._head.plan(amount)
        for tray in self._trays:
            tray.count -= plan.get(tray.denomination, 0)
        return plan