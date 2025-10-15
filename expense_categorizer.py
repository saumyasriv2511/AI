"""
Expense Categorizer Module
Automatically categorizes expenses using keyword matching and ML
"""

import re
from typing import Dict, List, Optional
import json
from collections import defaultdict


class ExpenseCategorizer:
    """
    Class to categorize expenses based on description and patterns
    """
    
    # Default category keywords
    DEFAULT_CATEGORIES = {
        'Food & Dining': [
            'restaurant', 'cafe', 'coffee', 'starbucks', 'mcdonald', 'burger',
            'pizza', 'food', 'dining', 'uber eats', 'doordash', 'grubhub',
            'delivery', 'takeout', 'grocery', 'supermarket', 'whole foods',
            'trader joe', 'safeway', 'walmart', 'target', 'bakery', 'deli'
        ],
        'Transportation': [
            'uber', 'lyft', 'taxi', 'gas', 'fuel', 'parking', 'metro',
            'transit', 'subway', 'bus', 'train', 'toll', 'car wash',
            'automotive', 'shell', 'chevron', 'exxon', 'bp', 'mobil'
        ],
        'Shopping': [
            'amazon', 'ebay', 'etsy', 'mall', 'store', 'shop', 'retail',
            'clothing', 'apparel', 'fashion', 'nike', 'adidas', 'gap',
            'h&m', 'zara', 'old navy', 'nordstrom', 'macy', 'kohls'
        ],
        'Entertainment': [
            'netflix', 'spotify', 'hulu', 'disney', 'youtube', 'movie',
            'theater', 'cinema', 'concert', 'ticket', 'game', 'gaming',
            'steam', 'playstation', 'xbox', 'nintendo', 'apple music'
        ],
        'Utilities': [
            'electric', 'power', 'gas company', 'water', 'internet',
            'cable', 'phone', 'verizon', 'att', 't-mobile', 'sprint',
            'comcast', 'utility', 'bill'
        ],
        'Healthcare': [
            'pharmacy', 'cvs', 'walgreens', 'rite aid', 'doctor', 'medical',
            'hospital', 'clinic', 'dental', 'vision', 'prescription',
            'health', 'insurance', 'copay'
        ],
        'Housing': [
            'rent', 'mortgage', 'hoa', 'property', 'apartment', 'landlord',
            'real estate', 'home', 'housing'
        ],
        'Education': [
            'school', 'university', 'college', 'tuition', 'books',
            'course', 'class', 'education', 'learning', 'udemy', 'coursera'
        ],
        'Fitness': [
            'gym', 'fitness', 'yoga', 'workout', 'sports', 'athletic',
            'equinox', 'planet fitness', '24 hour fitness', 'crossfit'
        ],
        'Travel': [
            'hotel', 'airbnb', 'airline', 'flight', 'airport', 'travel',
            'vacation', 'booking', 'expedia', 'kayak', 'united', 'delta',
            'american airlines', 'southwest'
        ],
        'Personal Care': [
            'salon', 'barber', 'haircut', 'spa', 'beauty', 'cosmetic',
            'sephora', 'ulta', 'grooming'
        ],
        'Subscriptions': [
            'subscription', 'membership', 'monthly', 'annual', 'recurring'
        ],
        'Income': [
            'salary', 'paycheck', 'deposit', 'payment received', 'refund',
            'reimbursement', 'interest', 'dividend'
        ],
        'Transfer': [
            'transfer', 'withdrawal', 'atm', 'cash'
        ]
    }
    
    def __init__(self, custom_categories: Optional[Dict[str, List[str]]] = None):
        """
        Initialize the categorizer
        
        Args:
            custom_categories: Optional custom category keywords dictionary
        """
        self.categories = self.DEFAULT_CATEGORIES.copy()
        if custom_categories:
            self.categories.update(custom_categories)
        
        # Statistics
        self.category_counts = defaultdict(int)
    
    def categorize_transaction(self, transaction: Dict) -> Dict:
        """
        Categorize a single transaction
        
        Args:
            transaction: Transaction dictionary with 'description' field
            
        Returns:
            Transaction dictionary with 'category' field added
        """
        description = transaction.get('description', '').lower()
        amount = transaction.get('amount', 0)
        
        # Skip if already categorized
        if transaction.get('category') and transaction['category'] != 'Uncategorized':
            return transaction
        
        # Determine if income or expense based on amount
        if amount > 0:
            # Check for income keywords first
            for keyword in self.categories.get('Income', []):
                if keyword in description:
                    transaction['category'] = 'Income'
                    self.category_counts['Income'] += 1
                    return transaction
        
        # Check all categories for keyword matches
        for category, keywords in self.categories.items():
            for keyword in keywords:
                if keyword in description:
                    transaction['category'] = category
                    self.category_counts[category] += 1
                    return transaction
        
        # Default to Uncategorized
        transaction['category'] = 'Uncategorized'
        self.category_counts['Uncategorized'] += 1
        return transaction
    
    def categorize_transactions(self, transactions: List[Dict]) -> List[Dict]:
        """
        Categorize a list of transactions
        
        Args:
            transactions: List of transaction dictionaries
            
        Returns:
            List of categorized transaction dictionaries
        """
        categorized = []
        for transaction in transactions:
            categorized.append(self.categorize_transaction(transaction))
        
        print(f"✓ Categorized {len(transactions)} transactions")
        self.print_category_summary()
        return categorized
    
    def add_category(self, category_name: str, keywords: List[str]):
        """
        Add a new category or update existing one
        
        Args:
            category_name: Name of the category
            keywords: List of keywords for this category
        """
        if category_name in self.categories:
            self.categories[category_name].extend(keywords)
        else:
            self.categories[category_name] = keywords
        print(f"✓ Added/updated category '{category_name}' with {len(keywords)} keywords")
    
    def remove_category(self, category_name: str):
        """
        Remove a category
        
        Args:
            category_name: Name of the category to remove
        """
        if category_name in self.categories:
            del self.categories[category_name]
            print(f"✓ Removed category '{category_name}'")
        else:
            print(f"✗ Category '{category_name}' not found")
    
    def get_categories(self) -> List[str]:
        """
        Get list of all available categories
        
        Returns:
            List of category names
        """
        return list(self.categories.keys())
    
    def print_category_summary(self):
        """
        Print summary of categorization results
        """
        if not self.category_counts:
            return
        
        print("\n📊 Category Summary:")
        print("-" * 40)
        for category, count in sorted(self.category_counts.items(), 
                                     key=lambda x: x[1], reverse=True):
            print(f"  {category}: {count}")
        print("-" * 40)
    
    def get_spending_by_category(self, transactions: List[Dict]) -> Dict[str, float]:
        """
        Calculate total spending by category
        
        Args:
            transactions: List of categorized transactions
            
        Returns:
            Dictionary of category: total_amount
        """
        spending = defaultdict(float)
        
        for transaction in transactions:
            category = transaction.get('category', 'Uncategorized')
            amount = transaction.get('amount', 0)
            
            # Only count expenses (negative amounts)
            if amount < 0:
                spending[category] += abs(amount)
        
        return dict(spending)
    
    def get_income_by_category(self, transactions: List[Dict]) -> Dict[str, float]:
        """
        Calculate total income by category
        
        Args:
            transactions: List of categorized transactions
            
        Returns:
            Dictionary of category: total_amount
        """
        income = defaultdict(float)
        
        for transaction in transactions:
            category = transaction.get('category', 'Uncategorized')
            amount = transaction.get('amount', 0)
            
            # Only count income (positive amounts)
            if amount > 0:
                income[category] += amount
        
        return dict(income)
    
    def save_categories(self, file_path: str):
        """
        Save category configuration to a JSON file
        
        Args:
            file_path: Path to save the JSON file
        """
        with open(file_path, 'w') as f:
            json.dump(self.categories, f, indent=2)
        print(f"✓ Categories saved to {file_path}")
    
    def load_categories(self, file_path: str):
        """
        Load category configuration from a JSON file
        
        Args:
            file_path: Path to the JSON file
        """
        with open(file_path, 'r') as f:
            self.categories = json.load(f)
        print(f"✓ Loaded categories from {file_path}")
