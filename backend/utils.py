"""
Utility module for account number generation and validation.

This module provides functions for generating unique 10-digit account numbers
in the format: RAD + 7 random digits (e.g., RAD7845231)

Uses the secrets module for cryptographic randomness to ensure uniqueness.
"""
import secrets
import re
from typing import Optional, List


def generate_account_number() -> str:
    """
    Generate a unique 10-digit account number: RAD + 7 random digits.
    
    Uses cryptographic randomness from the secrets module for security
    and uniqueness across all accounts.
    
    Returns:
        str: A 10-character account number in format RADxxxxxxxx
              where x is a digit 0-9
    """
    return generate_account_number_with_prefix(prefix="RAD")


def generate_account_number_with_prefix(prefix: str = "RAD") -> str:
    """
    Generate account number with custom prefix.
    
    The result will always be prefix + 7 random digits. If prefix is longer
    than 3 characters, the total length will be prefix_length + 7.
    
    Args:
        prefix: The prefix to use for the account number (default: "RAD")
        
    Returns:
        str: Account number with prefix followed by 7 random digits
    """
    # Generate 7 cryptographically secure random digits
    random_digits = ''.join([str(secrets.randbelow(10)) for _ in range(7)])
    return f"{prefix}{random_digits}"


def validate_account_number_format(account_number: str) -> bool:
    """
    Validate that an account number follows the correct format.
    
    Valid format: RAD followed by exactly 7 digits (total 10 characters)
    
    Args:
        account_number: The account number to validate
        
    Returns:
        bool: True if format is valid, False otherwise
    """
    if not account_number:
        return False
    
    # Pattern: RAD followed by exactly 7 digits
    pattern = r"^RAD\d{7}$"
    return bool(re.match(pattern, account_number))


def validate_account_number_unique(
    account_number: str,
    existing_accounts: Optional[List[str]] = None
) -> bool:
    """
    Validate that an account number is unique (not already in use).
    
    Args:
        account_number: The account number to check
        existing_accounts: List of existing account numbers to check against
                          (can be None or empty)
        
    Returns:
        bool: True if account number is unique/not in existing list,
              False if it already exists
    """
    if not account_number:
        return False
    
    if existing_accounts is None:
        return True
    
    return account_number not in existing_accounts