"""Tests for transaction history and account suites models."""
import pytest
from datetime import datetime
from schemas import (
    Transaction,
    EnrolledAccount,
    TransactionCreate,
    TransactionResponse,
    EnrolledAccountCreate,
    EnrolledAccountResponse,
    TRANSACTION_CATEGORIES,
    ACCOUNT_SUITES,
    ACCOUNT_TYPES,
)


class TestTransaction:
    """Tests for the Transaction model."""

    def test_transaction_creation_minimal(self):
        """Test creating a transaction with minimal required fields."""
        txn = Transaction(
            id="txn-001",
            account_id="RAD12345678",
            date=datetime(2026, 4, 15),
            description="Grocery store purchase",
            amount=-45.67,
            category="groceries"
        )
        assert txn.id == "txn-001"
        assert txn.account_id == "RAD12345678"
        assert txn.amount == -45.67
        assert txn.category == "groceries"
        assert txn.merchant_name is None

    def test_transaction_creation_full(self):
        """Test creating a transaction with all fields."""
        txn = Transaction(
            id="txn-002",
            account_id="RAD12345678",
            date=datetime(2026, 4, 16),
            description="Salary deposit",
            amount=5000.00,
            category="income",
            merchant_name="Employer Inc",
            created_at=datetime(2026, 4, 16, 10, 30)
        )
        assert txn.merchant_name == "Employer Inc"
        assert txn.amount == 5000.00

    def test_transaction_debit_positive(self):
        """Test that negative amounts represent debits."""
        txn = Transaction(
            id="txn-003",
            account_id="RAD12345678",
            date=datetime(2026, 4, 17),
            description="Coffee shop",
            amount=-5.50,
            category="dining"
        )
        assert txn.amount < 0

    def test_transaction_credit_positive(self):
        """Test that positive amounts represent credits."""
        txn = Transaction(
            id="txn-004",
            account_id="RAD12345678",
            date=datetime(2026, 4, 17),
            description="Refund",
            amount=25.00,
            category="other"
        )
        assert txn.amount > 0


class TestEnrolledAccount:
    """Tests for the EnrolledAccount model."""

    def test_enrolled_account_checking(self):
        """Test creating a checking account."""
        account = EnrolledAccount(
            id="acc-001",
            suite_id="radisson-one",
            account_type="checking",
            product_name="Radisson One Checking",
            account_number="RAD12345678",
            status="active",
            balance=1500.00,
            opened_date=datetime(2025, 1, 15),
            features={"debit_card": True, "online_banking": True}
        )
        assert account.account_type == "checking"
        assert account.suite_id == "radisson-one"
        assert account.credit_limit is None

    def test_enrolled_account_credit_card(self):
        """Test creating a credit card account."""
        account = EnrolledAccount(
            id="acc-002",
            suite_id="radisson-premier",
            account_type="credit-card",
            product_name="Radisson Premier Rewards Card",
            account_number="RAD87654321",
            status="active",
            balance=-500.00,
            opened_date=datetime(2024, 6, 1),
            features={"rewards": True, "travel_benefits": True},
            credit_limit=10000.00,
            apr=19.99
        )
        assert account.account_type == "credit-card"
        assert account.credit_limit == 10000.00
        assert account.apr == 19.99

    def test_enrolled_account_loan(self):
        """Test creating a loan account."""
        account = EnrolledAccount(
            id="acc-003",
            suite_id="radisson-confidence",
            account_type="loan",
            product_name="Radisson Confidence Auto Loan",
            account_number="RAD11223344",
            status="active",
            balance=15000.00,
            opened_date=datetime(2025, 3, 1),
            features={"auto_loan": True},
            original_amount=25000.00,
            monthly_payment=450.00,
            term_months=60,
            apr=6.5
        )
        assert account.account_type == "loan"
        assert account.original_amount == 25000.00
        assert account.monthly_payment == 450.00
        assert account.term_months == 60

    def test_enrolled_account_savings(self):
        """Test creating a savings account."""
        account = EnrolledAccount(
            id="acc-004",
            suite_id="radisson-confidence",
            account_type="savings",
            product_name="Radisson Confidence Savings",
            account_number="RAD99887766",
            status="active",
            balance=5000.00,
            opened_date=datetime(2024, 9, 15),
            features={"apy": 2.5}
        )
        assert account.account_type == "savings"

    def test_enrolled_account_closed_status(self):
        """Test account with closing/closed status."""
        account = EnrolledAccount(
            id="acc-005",
            suite_id="radisson-one",
            account_type="checking",
            product_name="Radisson One Checking",
            account_number="RAD55556666",
            status="closed",
            balance=0.0,
            opened_date=datetime(2020, 1, 1),
            features={}
        )
        assert account.status == "closed"


class TestConstants:
    """Tests for schema constants."""

    def test_transaction_categories(self):
        """Test that all required categories are defined."""
        assert "income" in TRANSACTION_CATEGORIES
        assert "shopping" in TRANSACTION_CATEGORIES
        assert "groceries" in TRANSACTION_CATEGORIES
        assert "entertainment" in TRANSACTION_CATEGORIES
        assert "transfer" in TRANSACTION_CATEGORIES
        assert "bills" in TRANSACTION_CATEGORIES
        assert "dining" in TRANSACTION_CATEGORIES
        assert "travel" in TRANSACTION_CATEGORIES
        assert "other" in TRANSACTION_CATEGORIES

    def test_account_suites(self):
        """Test that all account suites are defined."""
        assert "radisson-one" in ACCOUNT_SUITES
        assert "radisson-confidence" in ACCOUNT_SUITES
        assert "radisson-premier" in ACCOUNT_SUITES

    def test_account_types(self):
        """Test that all account types are defined."""
        assert "checking" in ACCOUNT_TYPES
        assert "savings" in ACCOUNT_TYPES
        assert "credit-card" in ACCOUNT_TYPES
        assert "loan" in ACCOUNT_TYPES
        assert "mortgage" in ACCOUNT_TYPES


class TestRequestResponseModels:
    """Tests for API request/response models."""

    def test_transaction_create(self):
        """Test TransactionCreate model."""
        req = TransactionCreate(
            account_id="RAD12345678",
            date=datetime(2026, 4, 15),
            description="Test transaction",
            amount=-25.00,
            category="shopping"
        )
        assert req.account_id == "RAD12345678"
        assert req.amount == -25.00

    def test_transaction_response(self):
        """Test TransactionResponse model."""
        resp = TransactionResponse(
            id="txn-001",
            account_id="RAD12345678",
            date=datetime(2026, 4, 15),
            description="Test transaction",
            amount=-25.00,
            category="shopping",
            created_at=datetime(2026, 4, 15, 12, 0)
        )
        assert resp.id == "txn-001"

    def test_enrolled_account_create(self):
        """Test EnrolledAccountCreate model."""
        req = EnrolledAccountCreate(
            suite_id="radisson-one",
            account_type="checking",
            product_name="Radisson One Checking",
            account_number="RAD12345678",
            status="active",
            opened_date=datetime(2026, 1, 1)
        )
        assert req.suite_id == "radisson-one"
        assert req.balance == 0.0

    def test_enrolled_account_response(self):
        """Test EnrolledAccountResponse model."""
        resp = EnrolledAccountResponse(
            id="acc-001",
            suite_id="radisson-premier",
            account_type="credit-card",
            product_name="Radisson Premier Card",
            account_number="RAD12345678",
            status="active",
            balance=-200.00,
            opened_date=datetime(2025, 1, 1),
            features={"rewards": True},
            credit_limit=5000.00,
            apr=24.99
        )
        assert resp.credit_limit == 5000.00
        assert resp.apr == 24.99


class TestBackwardCompatibility:
    """Tests to ensure backward compatibility with existing schemas."""

    def test_enrolled_checking_still_works(self):
        """Test that existing EnrolledChecking schema is available."""
        from schemas import EnrolledChecking
        checking = EnrolledChecking(
            id="chk-001",
            type="checking",
            account_number="RAD11111111",
            status="active",
            opened_date=datetime(2025, 1, 1),
            balance=1000.00
        )
        assert checking.type == "checking"

    def test_enrolled_savings_still_works(self):
        """Test that existing EnrolledSavings schema is available."""
        from schemas import EnrolledSavings
        savings = EnrolledSavings(
            id="sav-001",
            type="savings",
            account_number="RAD22222222",
            status="active",
            opened_date=datetime(2025, 1, 1),
            balance=5000.00,
            apy=2.5
        )
        assert savings.apy == 2.5

    def test_enrolled_credit_card_still_works(self):
        """Test that existing EnrolledCreditCard schema is available."""
        from schemas import EnrolledCreditCard
        card = EnrolledCreditCard(
            id="cc-001",
            type="credit-card",
            card_number="****1234",
            status="active",
            opened_date=datetime(2025, 1, 1),
            balance=100.00,
            credit_limit=2000.00,
            apr=24.99
        )
        assert card.credit_limit == 2000.00

    def test_enrolled_loan_still_works(self):
        """Test that existing EnrolledLoan schema is available."""
        from schemas import EnrolledLoan
        loan = EnrolledLoan(
            id="ln-001",
            type="loan",
            status="active",
            opened_date=datetime(2025, 1, 1),
            original_amount=25000.00,
            current_balance=20000.00,
            monthly_payment=450.00,
            apr=6.5,
            term_months=60
        )
        assert loan.current_balance == 20000.00

    def test_pending_application_still_works(self):
        """Test that existing PendingApplication schema is available."""
        from schemas import PendingApplication
        app = PendingApplication(
            id="app-001",
            service_type="checking",
            product="Radisson One Checking",
            status="pending",
            submitted_date=datetime(2026, 4, 1),
            steps_completed=["identity_verification"],
            data={"ssn_last_4": "1234"}
        )
        assert app.status == "pending"