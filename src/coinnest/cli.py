"""Menu-driven CoinNest application."""

import logging

from .analysis import explain_index
from .auth import login
from .database import initialize_database
from .etl import run_etl
from .logging_config import configure_logging
from .repository import WalletRepository
from .seed import seed_database

logger = logging.getLogger(__name__)


def show_rows(rows):
    """Display database rows in a readable terminal format."""
    if not rows:
        print("No records found.")
        return

    for row in rows:
        print(" | ".join(str(value) for value in row))


def pause_and_return():
    """Wait before returning to the main dashboard."""
    input("\nPress Enter to return to the Dashboard...")


def show_dashboard():
    """Display all ten CoinNest operations."""
    print("\n" + "=" * 65)
    print("                  COINNEST")
    print("          DIGITAL WALLET MONITOR")
    print("=" * 65)

    print("1. Seed demo data (10,000 customers / 30,000 transactions)")
    print("2. View customers")
    print("3. Add customer")
    print("4. Update customer details")
    print("5. Delete customer")
    print("6. View recent transactions")
    print("7. Daily success/failure rates by payment method")
    print("8. Demonstrate retry failed payment")
    print("9. Run Pandas ETL pipeline")
    print("10. Compare SQL query plan before/after index")
    print("0. Logout")

    print("=" * 65)
    return input("Choose an option: ").strip()


def run_operation(operation, conn, repo):
    """Execute the selected operation and display its result."""

    try:
        if operation == "seed_data":
            conn.close()
            conn = seed_database()
            repo = WalletRepository(conn)
            print("\nDemo data is ready.")

        elif operation == "view_customers":
            print("\n========== CUSTOMER RECORDS ==========")
            show_rows(repo.list_customers()[:20])

        elif operation == "add_customer":
            print("\n========== ADD CUSTOMER ==========")

            name = input("Full name: ").strip()
            email = input("Email: ").strip()
            phone = input("Phone: ").strip()

            customer_id = repo.add_customer(name, email, phone)

            print("\nCustomer added successfully.")
            print("Customer ID:", customer_id)

        elif operation == "update_customer":
            print("\n========== UPDATE CUSTOMER ==========")

            customer_id = int(input("Customer ID: "))
            customer = repo.get_customer(customer_id)

            if customer is None:
                print("\nCustomer not found.")
            else:
                print("\nLeave a field blank to keep its current value.")

                name = input(f"Full name [{customer['full_name']}]: ").strip()

                email = input(f"Email [{customer['email']}]: ").strip()

                phone = input(f"Phone [{customer['phone']}]: ").strip()

                name = name or customer["full_name"]
                email = email or customer["email"]
                phone = phone or customer["phone"]

                updated = repo.update_customer_details(
                    customer_id, name, email, phone
                )

                if updated:
                    print("\nCustomer details updated successfully.")
                else:
                    print("\nCustomer details could not be updated.")

        elif operation == "delete_customer":
            print("\n========== DELETE CUSTOMER ==========")

            customer_id = int(input("Customer ID: "))
            deleted = repo.delete_customer(customer_id)

            if deleted:
                print("\nCustomer deleted successfully.")
            else:
                print("\nCustomer not found.")

        elif operation == "view_transactions":
            print("\n========== RECENT TRANSACTIONS ==========")
            show_rows(repo.list_transactions())

        elif operation == "daily_rates":
            print("\n========== DAILY PAYMENT ANALYSIS ==========")
            show_rows(repo.daily_rates())

        elif operation == "retry_payment":
            print("\n========== RETRY FAILED PAYMENT ==========")

            transaction_id = int(
                input("Transaction ID (use a FAILED transaction): ")
            )

            print("\nDemo outcomes: attempt 1 fails, attempt 2 succeeds.")

            result = repo.retry_demo_payment(transaction_id, [False, True])

            print("\nFinal result:", "SUCCESS" if result else "FAILED")

        elif operation == "run_etl":
            print("\n========== PANDAS ETL PIPELINE ==========")

            cleaned_rows = run_etl()

            print("\nCleaned and loaded rows:", cleaned_rows)

        elif operation == "query_plan":
            print("\n========== DATABASE PERFORMANCE ==========")

            before, after = explain_index()

            print("\nBEFORE INDEX:")
            show_rows(before)

            print("\nAFTER INDEX:")
            show_rows(after)

    except Exception as exc:
        conn.rollback()
        logger.exception("Operation failed")
        print("\nOperation failed:", exc)

    pause_and_return()

    return conn, repo


def main():
    """Authenticate and run the CoinNest dashboard."""

    configure_logging()

    while login():
        conn = initialize_database()
        repo = WalletRepository(conn)

        operations = {
            "1": "seed_data",
            "2": "view_customers",
            "3": "add_customer",
            "4": "update_customer",
            "5": "delete_customer",
            "6": "view_transactions",
            "7": "daily_rates",
            "8": "retry_payment",
            "9": "run_etl",
            "10": "query_plan",
        }

        try:
            while True:
                choice = show_dashboard()

                if choice == "0":
                    print("\nYou have been logged out of CoinNest.")
                    break

                operation = operations.get(choice)

                if operation is None:
                    print("\nInvalid selection. Please try again.")
                    pause_and_return()
                    continue

                conn, repo = run_operation(operation, conn, repo)

        except (KeyboardInterrupt, EOFError):
            print("\nReturning to login...")

        finally:
            conn.close()


if __name__ == "__main__":
    main()
