from datetime import date, datetime, timedelta
from decimal import Decimal
from entity.customer import Customer
from entity.account import SavingsAccount, CheckingAccount
from entity.transaction import Transaction, TransferTransaction
from entity.card import Card
from entity.fraud_flag import FraudFlag
from dao.customer_service import CustomerService
from dao.account_service import AccountService
from dao.transaction_service import TransactionService
from dao.card_service import CardService
from dao.fraud_detection_service import FraudDetectionService
from dao.database_context import DatabaseContext
from dao.report_generator import ReportGenerator
from exception.exceptions import BankSphereError
from util.db_connection import DBConnection


class MainModule:
    def __init__(self):
        self.db_context = DatabaseContext()
        conn = self.db_context.connection
        self.fraud_service = FraudDetectionService(conn)
        self.customer_service = CustomerService(conn)
        self.account_service = AccountService(conn)
        self.transaction_service = TransactionService(conn, fraud_service=self.fraud_service)
        self.card_service = CardService(conn)
        self.report_generator = ReportGenerator(conn)

    def _customer_menu(self):
        print("\n--- Customer Operations ---")
        print("1. GetCustomerById")
        print("2. GetCustomerByNationalId")
        print("3. RegisterCustomer")
        print("4. UpdateCustomer")
        print("5. DeleteCustomer")
        choice = input("Select operation: ").strip()

        if choice == "1":
            cid = int(input("Enter CustomerID: "))
            print(self.customer_service.get_customer_by_id(cid))
        elif choice == "2":
            nid = input("Enter NationalID: ").strip()
            print(self.customer_service.get_customer_by_national_id(nid))
        elif choice == "3":
            fn = input("First Name: ").strip()
            ln = input("Last Name: ").strip()
            em = input("Email: ").strip()
            nid = input("NationalID: ").strip()
            created = self.customer_service.register_customer(
                Customer(first_name=fn, last_name=ln, email=em, national_id=nid)
            )
            print("Registered:", created)
        elif choice == "4":
            cid = int(input("CustomerID to update: "))
            fn = input("New First Name: ").strip()
            ln = input("New Last Name: ").strip()
            em = input("New Email: ").strip()
            nid = input("New NationalID: ").strip()
            updated = self.customer_service.update_customer(
                Customer(customer_id=cid, first_name=fn, last_name=ln, email=em, national_id=nid)
            )
            print("Updated:", updated)
        elif choice == "5":
            cid = int(input("CustomerID to delete: "))
            print("Deleted:", self.customer_service.delete_customer(cid))

    def _account_menu(self):
        print("\n--- Account Operations ---")
        print("1. GetAccountById")
        print("2. GetAccountsByCustomerId")
        print("3. OpenAccount")
        print("4. UpdateAccount")
        print("5. CloseAccount")
        choice = input("Select operation: ").strip()

        if choice == "1":
            aid = int(input("Enter AccountID: "))
            print(self.account_service.get_account_by_id(aid))
        elif choice == "2":
            cid = int(input("Enter CustomerID: "))
            for acc in self.account_service.get_accounts_by_customer_id(cid):
                print(acc)
        elif choice == "3":
            cid = int(input("CustomerID: "))
            atype = input("AccountType (Savings/Checking): ").strip()
            bal = Decimal(input("Initial Balance: ").strip())
            acc = (
                CheckingAccount(customer_id=cid, balance=bal)
                if atype.lower() == "checking"
                else SavingsAccount(customer_id=cid, balance=bal)
            )
            print("Opened:", self.account_service.open_account(acc))
        elif choice == "4":
            aid = int(input("AccountID to update: "))
            acc = self.account_service.get_account_by_id(aid)
            acc.status = input(f"New Status ({acc.status}): ").strip() or acc.status
            print("Updated:", self.account_service.update_account(acc))
        elif choice == "5":
            aid = int(input("AccountID to close: "))
            print("Closed:", self.account_service.close_account(aid))

    def _transaction_menu(self):
        print("\n--- Transaction Operations ---")
        print("1. Deposit")
        print("2. Withdraw")
        print("3. Transfer")
        print("4. GetStatement")
        choice = input("Select operation: ").strip()

        if choice == "1":
            aid = int(input("AccountID: "))
            amt = Decimal(input("Deposit Amount: "))
            print("Completed:", self.transaction_service.deposit(aid, amt))
        elif choice == "2":
            aid = int(input("AccountID: "))
            amt = Decimal(input("Withdrawal Amount: "))
            print("Completed:", self.transaction_service.withdraw(aid, amt))
        elif choice == "3":
            src = int(input("From AccountID: "))
            dst = int(input("To AccountID: "))
            amt = Decimal(input("Transfer Amount: "))
            print("Completed:", self.transaction_service.transfer(src, dst, amt))
        elif choice == "4":
            aid = int(input("AccountID: "))
            start = datetime.now() - timedelta(days=365 * 2)
            end = datetime.now()
            for tx in self.transaction_service.get_statement(aid, start, end):
                print(tx)

    def _card_menu(self):
        print("\n--- Card Operations ---")
        print("1. GetCardsByAccountId")
        print("2. IssueCard")
        print("3. BlockCard")
        print("4. Authorize")
        choice = input("Select operation: ").strip()

        if choice == "1":
            aid = int(input("AccountID: "))
            for c in self.card_service.get_cards_by_account_id(aid):
                print(c)
        elif choice == "2":
            aid = int(input("AccountID: "))
            print("Issued:", self.card_service.issue_card(aid))
        elif choice == "3":
            cid = int(input("CardID: "))
            print("Blocked:", self.card_service.block_card(cid))
        elif choice == "4":
            cid = int(input("CardID: "))
            amt = Decimal(input("Amount: "))
            print("Authorized:", self.card_service.authorize(cid, amt))

    def _fraud_menu(self):
        print("\n--- Fraud Detection Operations ---")
        print("1. Evaluate(transactionId)")
        print("2. GetUnreviewedFlags()")
        print("3. ReviewFlag(flagId)")
        choice = input("Select operation: ").strip()

        if choice == "1":
            tid = int(input("TransactionID: "))
            print("Evaluation Result:", self.fraud_service.evaluate(tid))
        elif choice == "2":
            for flag in self.fraud_service.get_unreviewed_flags():
                print(flag)
        elif choice == "3":
            fid = int(input("FlagID: "))
            print("Reviewed:", self.fraud_service.review_flag(fid))

    def _database_context_menu(self):
        print("\n--- Database Context Operations ---")
        print("Connection Healthy:", self.db_context.test_connection())
        rows = self.db_context.execute_query("SELECT COUNT(*) FROM Customer")
        print("Total Customers in DB:", rows[0][0] if rows else 0)

    def _report_generator_menu(self):
        print("\n--- Report Generator Operations ---")
        print("1. Account Statement Report")
        print("2. Monthly Volume Report")
        print("3. Top Spenders Report")
        print("4. Unreviewed Fraud Flags Report")
        choice = input("Select report: ").strip()

        if choice == "1":
            aid = int(input("AccountID: "))
            rep = self.report_generator.generate_account_statement(
                aid, datetime.now() - timedelta(days=365 * 2), datetime.now()
            )
            print(rep)
        elif choice == "2":
            for row in self.report_generator.generate_monthly_volume():
                print(row)
        elif choice == "3":
            for row in self.report_generator.generate_top_spenders():
                print(row)
        elif choice == "4":
            for flag in self.report_generator.generate_unreviewed_fraud_report():
                print(flag)

    def _domain_demo_menu(self):
        print("\n--- Domain Operations Demo (Section 4.1) ---")
        Customer.reset_registry()
        cust = Customer(101, "Demo", "User", "demo@banksphere.com", "NID-DEMO-01", enforce_unique_registry=True)
        sav = SavingsAccount(account_id=201, customer_id=101, balance=Decimal("1000.00"), interest_rate=Decimal("0.06"))
        chk = CheckingAccount(account_id=202, customer_id=101, balance=Decimal("200.00"), overdraft_limit=Decimal("300.00"))
        cust.open_account(sav)
        cust.open_account(chk)

        interest = sav.apply_monthly_interest()
        print(f"Savings after monthly interest (+{interest}): {sav}")

        transfer = TransferTransaction(
            transaction_id=301,
            account_id=201,
            amount=Decimal("250.00"),
            related_account_id=202,
            source_account=sav,
            related_account=chk,
        )
        transfer.execute()
        print(f"After Transfer of 250.00 -> Savings: {sav.balance}, Checking: {chk.balance}")

        card = Card(401, 201, "**** **** **** 9999", date(2029, 12, 31), "Active")
        print("Card authorized:", card.authorize_transaction(50.0))
        card.block()
        print("Card status after block():", card.status)

        flag = FraudFlag(501, 301, "Demo flag", datetime.now(), False)
        flag.mark_reviewed()
        print("FraudFlag after mark_reviewed():", flag)

    def run(self):
        while True:
            print("\n================ BankSphere Console ================")
            print("1. Customer operations")
            print("2. Account operations")
            print("3. Transaction operations")
            print("4. Card operations")
            print("5. Fraud Detection operations")
            print("6. Database Context operations")
            print("7. Report Generator operations")
            print("8. Domain operations")
            print("9. Reports (All summary reports)")
            print("0. Exit")
            option = input("Choose an option: ").strip()

            try:
                if option == "1":
                    self._customer_menu()
                elif option == "2":
                    self._account_menu()
                elif option == "3":
                    self._transaction_menu()
                elif option == "4":
                    self._card_menu()
                elif option == "5":
                    self._fraud_menu()
                elif option == "6":
                    self._database_context_menu()
                elif option == "7":
                    self._report_generator_menu()
                elif option == "8":
                    self._domain_demo_menu()
                elif option == "9":
                    print("Monthly Volume:", self.report_generator.generate_monthly_volume())
                    print("Top Spenders:", self.report_generator.generate_top_spenders())
                    print("Unreviewed Flags:", self.report_generator.generate_unreviewed_fraud_report())
                elif option == "0":
                    print("Closing connection and exiting BankSphere...")
                    DBConnection.close_connection()
                    break
                else:
                    print("Invalid option. Please select 0-9.")
            except (BankSphereError, ValueError, RuntimeError) as err:
                print(f"[Error] {type(err).__name__}: {err}")
            except Exception as exc:
                print(f"[Unexpected Error] {exc}")

    @staticmethod
    def main():
        app = MainModule()
        app.run()


if __name__ == "__main__":
    MainModule.main()
