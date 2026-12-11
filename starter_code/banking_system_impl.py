from banking_system import BankingSystem


class BankingSystemImpl(BankingSystem):

    def __init__(self):
        # TODO: initializing an empty dictionary to store my accounts. 
        self.accounts = {}

    # TODO: implement interface methods here
    def create_account(self, timestamp: int, account_id: str) -> bool:

        # Check if the account already exists
        if account_id in self.accounts:
            return False
        # Create a new account with an initial balance of zero
        self.accounts[account_id] = {"balance":0}

        # Level 2: Initialize outgoing transaction total
        self.accounts[account_id]["outgoing"] = 0

        # Return True if the account was created
        return True

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:

        # Check if the account exists
        if account_id not in self.accounts:
            return None
        # Add the amount to the current balance
        self.accounts[account_id]["balance"] += amount
        # Return the updated balance
        return self.accounts[account_id]["balance"]

    def transfer(self, timestamp: int, source_account_id: str,
                 target_account_id: str, amount: int) -> int | None:

        # Check if both accounts exist
        if source_account_id not in self.accounts or target_account_id not in self.accounts:
            return None
        # Check if the source and target accounts are the same
        if source_account_id == target_account_id:
            return None
        # Check if the source account has enough money
        if self.accounts[source_account_id]["balance"] < amount:
            return None
        # Subtract the amount from the source account
        self.accounts[source_account_id]["balance"] -= amount 
        # Add the amount to the target account
        self.accounts[target_account_id]["balance"] += amount

        # Level 2: Update outgoing transaction total
        self.accounts[source_account_id]["outgoing"] += amount

        # Return the remaining balance of the source account
        return self.accounts[source_account_id]["balance"]

    # Level 2: Rank accounts by outgoing transactions
    def top_spenders(self, timestamp: int, n: int) -> list[str]:

        # Sort by outgoing amount and break ties alphabetically
        ranked_accounts = sorted(
            self.accounts.items(),
            key=lambda account: (-account[1]["outgoing"], account[0])
        )

        # Return the top n accounts
        return [
            f"{account_id}({data['outgoing']})"
            for account_id, data in ranked_accounts[:n]
        ]