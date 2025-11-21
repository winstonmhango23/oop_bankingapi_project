"""Test cases for the banking API"""
import unittest
import sys
import os
import asyncio
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from models.base import Address
from models.bank import Bank
from models.customer import Customer
from models.account import SavingsAccount, CheckingAccount
from decimal import Decimal


class TestBankingAPI(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method.
        
        Creates a common test address that can be used across all test methods
        to avoid duplicating address creation code in each test.
        """
        # Create test address
        self.address = Address(
            street="123 Main St",
            city="Anytown",
            state="NY",
            zip_code="12345",
            country="USA"
        )
        
        # Create an event loop for async tests
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
    
    def tearDown(self):
        """Clean up after each test method."""
        self.loop.close()
    
    def async_test(self, coro):
        """Helper method to run async tests."""
        return self.loop.run_until_complete(coro)
    
    def test_create_bank(self):
        """Test creating a bank.
        
        Verifies that a Bank object can be instantiated correctly with the provided
        name, address, and BIC code. Also checks that a newly created bank has no
        branches initially.
        """
        bank = Bank("Test Bank", self.address, "TESTBANK123")
        self.assertEqual(bank.name, "Test Bank")
        self.assertEqual(bank.bic_code, "TESTBANK123")
        self.assertEqual(len(bank.branches), 0)
    
    def test_create_customer(self):
        """Test creating a customer.
        
        Verifies that a Customer object can be instantiated correctly with the provided
        personal information and address. Also checks that a newly created customer
        has the expected initial state, including having KYC verification set to False.
        """
        customer = Customer("John Doe", "john@example.com", "555-1234", self.address, "CUST001")
        self.assertEqual(customer.name, "John Doe")
        self.assertEqual(customer.email, "john@example.com")
        self.assertEqual(customer.customer_id, "CUST001")
        self.assertFalse(customer.kyc_verified)
    
    def test_create_savings_account(self):
        """Test creating a savings account.
        
        Verifies that a SavingsAccount object can be instantiated correctly with the provided
        parameters. Checks that the account type is set to 'savings', the interest rate is
        correctly assigned, and the initial balance is zero.
        """
        account = SavingsAccount("John's Savings", "CUST001", "BRANCH001", Decimal('0.05'))
        self.assertEqual(account.account_type.value, "savings")
        self.assertEqual(account.interest_rate, Decimal('0.05'))
        self.assertEqual(account.balance, Decimal('0.00'))
    
    def test_create_checking_account(self):
        """Test creating a checking account.
        
        Verifies that a CheckingAccount object can be instantiated correctly with the provided
        parameters. Checks that the account type is set to 'checking', the overdraft limit is
        correctly assigned, and the initial balance is zero.
        """
        account = CheckingAccount("John's Checking", "CUST001", "BRANCH001", Decimal('100.00'))
        self.assertEqual(account.account_type.value, "checking")
        self.assertEqual(account.overdraft_limit, Decimal('100.00'))
        self.assertEqual(account.balance, Decimal('0.00'))
    
    def test_deposit_funds(self):
        """Test depositing funds into an account.
        
        Verifies that funds can be deposited into a savings account correctly.
        Checks that the account balance is updated, the transaction is marked as
        processed, and that the transaction is recorded in the account's transaction history.
        """
        account = SavingsAccount("John's Savings", "CUST001", "BRANCH001")
        transaction = account.deposit(Decimal('100.00'), "Initial deposit")
        
        self.assertEqual(account.balance, Decimal('100.00'))
        self.assertTrue(transaction.processed)
        self.assertEqual(len(account.transactions), 1)
    
    def test_withdraw_funds(self):
        """Test withdrawing funds from an account.
        
        Verifies that funds can be withdrawn from a savings account correctly.
        First deposits funds into the account, then withdraws a portion of those funds.
        Checks that the account balance is updated correctly, the transaction is marked
        as processed, and that the transaction is recorded in the account's transaction history.
        """
        account = SavingsAccount("John's Savings", "CUST001", "BRANCH001")
        account.deposit(Decimal('100.00'))
        transaction = account.withdraw(Decimal('50.00'), "ATM withdrawal")
        
        self.assertEqual(account.balance, Decimal('50.00'))
        self.assertTrue(transaction.processed)
        self.assertEqual(len(account.transactions), 2)
    
    def test_transfer_funds(self):
        """Test transferring funds between two accounts.
        
        Verifies that funds can be transferred from one account to another correctly.
        Creates two different account types (savings and checking), deposits funds into
        the first account, then transfers some of those funds to the second account.
        Checks that both account balances are updated correctly and the transaction
        is marked as processed.
        """
        account1 = SavingsAccount("John's Savings", "CUST001", "BRANCH001")
        account2 = CheckingAccount("John's Checking", "CUST001", "BRANCH001")
        
        account1.deposit(Decimal('100.00'))
        transaction = account1.transfer(account2, Decimal('50.00'), "Transfer to checking")
        
        self.assertEqual(account1.balance, Decimal('50.00'))
        self.assertEqual(account2.balance, Decimal('50.00'))
        self.assertTrue(transaction.processed)
    
    def test_apply_interest(self):
        """Test applying interest to a savings account.
        
        Verifies that interest can be correctly applied to a savings account.
        Creates a savings account with a 10% interest rate, deposits $100,
        then applies interest. Checks that the balance is updated correctly
        (should be $110 after 10% interest on $100), the transaction is marked
        as processed, and the transaction description is correct.
        """
        account = SavingsAccount("John's Savings", "CUST001", "BRANCH001", Decimal('0.10'))  # 10% interest
        account.deposit(Decimal('100.00'))
        transaction = account.apply_interest()
        
        # Balance should be $110.00 (100 + 10% of 100)
        self.assertEqual(account.balance, Decimal('110.00'))
        self.assertTrue(transaction.processed)
        self.assertEqual(transaction.description, "Interest payment at 10.00%")


if __name__ == '__main__':
    unittest.main()