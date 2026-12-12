from banking_system import BankingSystem
import heapq

class BankingSystemImpl(BankingSystem):
    def __init__(self):
        # TODO: initializing an empty dictionary to store my accounts. 
        self.accounts = {}
        # Level 3 number of payments made so far
        self.payment_count = 0
        # Level 3 payment id -> {"account_id" .., "status":...}
        self.payments = {}
        # Level 3 minimum heap of (due time, payment number, payment id, cashback amount)
        self.pending_cashbacks = []
        # Level 4: Store historical account balances 
        self.historical_balances = {}

    # TODO: implement interface methods here
    #Level 3 refund every cashback that is due
    def process_cashbacks(self, timestamp:int) -> None:

        while self.pending_cashbacks and self.pending_cashbacks[0][0] <= timestamp:
            due, number, payment_id, cashback = heapq.heappop(self.pending_cashbacks)
            record = self.payments[payment_id]
            self.accounts[record["account_id"]]["balance"] += cashback
            record["status"] = "CASHBACK_RECEIVED"

            # Level 4: record balances after cashback 
            self.historical_balances[record["account_id"]].append((due, self.accounts[record["account_id"]]["balance"]))

    def create_account(self, timestamp: int, account_id: str) -> bool:
        self.process_cashbacks(timestamp)
        # Check if the account already exists
        if account_id in self.accounts:
            return False
        # Create a new account with an initial balance of zero
        self.accounts[account_id] = {"balance":0}

        #Level 4: initial account balance record 

        if account_id not in self.historical_balances:
            self.historical_balances[account_id] = []
        self.historical_balances[account_id].append((timestamp, 0))
    
        # Level 2: Initialize outgoing transaction total
        self.accounts[account_id]["outgoing"] = 0

        # Return True if the account was created
        return True

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        self.process_cashbacks(timestamp)


        # Check if the account exists
        if account_id not in self.accounts:
            return None
        # Add the amount to the current balance
        self.accounts[account_id]["balance"] += amount

        # Level 4: record balance after the deposit 
        self.historical_balances[account_id].append((timestamp,self.accounts[account_id]["balance"]))
        # Return the updated balance
        return self.accounts[account_id]["balance"]

    def transfer(self, timestamp: int, source_account_id: str,
                 target_account_id: str, amount: int) -> int | None:
        self.process_cashbacks(timestamp)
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

        #Level 4: record balances after transfer 
        self.historical_balances[source_account_id].append((timestamp, self.accounts[source_account_id]["balance"]))
        self.historical_balances[target_account_id].append((timestamp, self.accounts[target_account_id]["balance"]))

        # Level 2: Update outgoing transaction total
        self.accounts[source_account_id]["outgoing"] += amount

        # Return the remaining balance of the source account
        return self.accounts[source_account_id]["balance"]

    # Level 2: Rank accounts by outgoing transactions
    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        self.process_cashbacks(timestamp)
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

    # Level 3
    def pay(self, timestamp: int, account_id: str, amount: int) -> str | None:
        self.process_cashbacks(timestamp)
        # Checks if the account exists and if there is sufficient funds
        if (account_id not in self.accounts 
            or amount > self.accounts[account_id]["balance"]):
            
            return None
        #withdraw the amount and add it to outgoing
        self.accounts[account_id]["balance"] -= amount
        self.accounts[account_id]["outgoing"] += amount

        #Level 4: record balances after the payment 
        self.historical_balances[account_id].append((timestamp,self.accounts[account_id]["balance"]))

        # Build the payment id from the running count
        self.payment_count += 1
        payment_id = "payment" + str(self.payment_count)
        self.payments[payment_id] = {"account_id":account_id, "status": "IN_PROGRESS"}

        #Schedule the cashback 2% rounded down, due 24 hrs
        heapq.heappush(self.pending_cashbacks, (timestamp + 86400000, self.payment_count, payment_id, amount * 2 // 100))

        return payment_id

    #Level 3 look up the status of a payment
    def get_payment_status(self, timestamp:int, account_id:str, payment:str) -> str | None:
        self.process_cashbacks(timestamp)

        if account_id not in self.accounts:
            return None
        record = self.payments.get(payment)
        if record is None or record["account_id"] != account_id:
            return None
        return record["status"]


# level 4: merge two accounts 
    def merge_accounts(self, timestamp: int, account_id_1: str, account_id_2: str) -> bool:        
        self.process_cashbacks(timestamp)

        # Check if both accounts exist
        if account_id_1 not in self.accounts or account_id_2 not in self.accounts:
            return False

        # Check if both accounts are the same
        if account_id_1 == account_id_2:
            return False
        
        # Merge balances and outgoing amounts
        self.accounts[account_id_1]["balance"] += self.accounts[account_id_2]["balance"]
        self.accounts[account_id_1]["outgoing"] += self.accounts[account_id_2]["outgoing"]

        # Transfer payment ownership
        for record in self.payments.values():
            if record["account_id"] == account_id_2:
                record["account_id"] = account_id_1


        # Level 4: Record balances after merging
        self.historical_balances[account_id_1].append((timestamp, self.accounts[account_id_1]["balance"]))
        self.historical_balances[account_id_2].append((timestamp,None))

        # Remove the second account
        del self.accounts[account_id_2]

        return True


    # Level 4: Get historical account balance
    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> int | None:
        self.process_cashbacks(timestamp)


        # Check if the account has historical records
        if account_id not in self.historical_balances:
            return None

        # Find the balance at the requested time
        for time, balance in reversed(self.historical_balances[account_id]):
            if time <= time_at:
                return balance

        return None