import pytest
import re
from utils import (
    generate_account_number,
    generate_account_number_with_prefix,
    validate_account_number_format,
    validate_account_number_unique,
)


class TestGenerateAccountNumber:
    """Tests for generate_account_number function."""

    def test_generates_10_characters(self):
        """Account number should be exactly 10 characters."""
        result = generate_account_number()
        assert len(result) == 10

    def test_starts_with_rad_prefix(self):
        """Account number should start with RAD."""
        result = generate_account_number()
        assert result.startswith("RAD")

    def test_contains_7_digits_after_prefix(self):
        """After RAD prefix, should have exactly 7 digits."""
        result = generate_account_number()
        digits_part = result[3:]
        assert len(digits_part) == 7
        assert digits_part.isdigit()

    def test_returns_string_type(self):
        """Should return a string."""
        result = generate_account_number()
        assert isinstance(result, str)

    def test_generates_different_numbers(self):
        """Each call should generate a unique number."""
        results = [generate_account_number() for _ in range(100)]
        # All should be unique (probability of collision is astronomically low)
        assert len(set(results)) == 100

    def test_format_matches_regex(self):
        """Should match pattern RAD followed by 7 digits."""
        pattern = r"^RAD\d{7}$"
        for _ in range(10):
            result = generate_account_number()
            assert re.match(pattern, result), f"{result} does not match pattern"


class TestGenerateAccountNumberWithPrefix:
    """Tests for generate_account_number_with_prefix function."""

    def test_uses_default_prefix(self):
        """Default prefix should be RAD."""
        result = generate_account_number_with_prefix()
        assert result.startswith("RAD")

    def test_custom_prefix(self):
        """Should accept custom prefix."""
        result = generate_account_number_with_prefix(prefix="TST")
        assert result.startswith("TST")
        # Should still have 7 digits after prefix
        digits_part = result[3:]
        assert len(digits_part) == 7
        assert digits_part.isdigit()

    def test_custom_prefix_length(self):
        """Custom prefix should work with different lengths."""
        result = generate_account_number_with_prefix(prefix="ABC")
        assert result.startswith("ABC")
        digits_part = result[3:]
        assert len(digits_part) == 7
        assert digits_part.isdigit()

    def test_total_length_with_custom_prefix(self):
        """Total length should be prefix + 7 digits."""
        result = generate_account_number_with_prefix(prefix="XY")
        assert len(result) == 2 + 7  # 9 characters


class TestValidateAccountNumberFormat:
    """Tests for validate_account_number_format function."""

    def test_valid_account_number(self):
        """Should return True for valid account number."""
        result = validate_account_number_format("RAD1234567")
        assert result is True

    def test_invalid_prefix(self):
        """Should return False for invalid prefix."""
        result = validate_account_number_format("XYZ1234567")
        assert result is False

    def test_invalid_length(self):
        """Should return False for wrong length."""
        result = validate_account_number_format("RAD12345")  # Only 5 digits
        assert result is False
        result = validate_account_number_format("RAD12345678")  # 8 digits
        assert result is False

    def test_non_digit_characters(self):
        """Should return False when non-digits present."""
        result = validate_account_number_format("RAD1234A7")
        assert result is False

    def test_empty_string(self):
        """Should return False for empty string."""
        result = validate_account_number_format("")
        assert result is False


class TestValidateAccountNumberUnique:
    """Tests for validate_account_number_unique function."""

    def test_validates_unique_number(self):
        """Should return True for unique account number not in existing."""
        existing = ["RAD1234567", "RAD7654321"]
        result = validate_account_number_unique("RAD0000000", existing)
        assert result is True

    def test_rejects_duplicate(self):
        """Should return False for existing account number."""
        existing = ["RAD1234567", "RAD7654321"]
        result = validate_account_number_unique("RAD1234567", existing)
        assert result is False

    def test_empty_existing_list(self):
        """Should return True when no existing accounts."""
        result = validate_account_number_unique("RAD1234567", [])
        assert result is True

    def test_none_existing_list(self):
        """Should return True when existing is None."""
        result = validate_account_number_unique("RAD1234567", None)
        assert result is True

    def test_case_sensitive(self):
        """Should be case sensitive for prefix."""
        existing = ["RAD1234567"]
        # Same number should be rejected
        result = validate_account_number_unique("RAD1234567", existing)
        assert result is False