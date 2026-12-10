from banking_system import BankingSystem


class BankingSystemImpl(BankingSystem):

    def __init__(self):
        self.accounts = {}
        self.outgoing = {}

    def create_account(self, timestamp: int, account_id: str) -> bool:
        if account_id in self.accounts:
            return False

        self.accounts[account_id] = 0
        self.outgoing[account_id] = 0

        return True

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        if account_id not in self.accounts:
            return None

        self.accounts[account_id] += amount
        return self.accounts[account_id]

    def transfer(self, timestamp: int, source_account_id: str,
                 target_account_id: str, amount: int) -> int | None:

        if source_account_id not in self.accounts:
            return None

        if target_account_id not in self.accounts:
            return None

        if source_account_id == target_account_id:
            return None

        if self.accounts[source_account_id] < amount:
            return None

        self.accounts[source_account_id] -= amount
        self.accounts[target_account_id] += amount

        self.outgoing[source_account_id] += amount

        return self.accounts[source_account_id]

    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        ranked_accounts = sorted(
            self.outgoing.items(),
            key=lambda account: (-account[1], account[0])
        )

        return [
            f"{account_id}({total})"
            for account_id, total in ranked_accounts[:n]
        ]