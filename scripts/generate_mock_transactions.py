import pandas as pd
import random
import os

def generate_mock_data(seed=42):
    random.seed(seed)
    
    transactions = []
    
    # 1. Income
    transactions.append(["2026-01-01", "Salary Corp", 5000.0, "USD", "Checking", "Salary Corp", "income"])
    transactions.append(["2026-01-15", "Freelance Client A", 800.0, "USD", "Checking", "Client A", "income"])
    transactions.append(["2026-01-20", "Amazon Refund", 45.0, "USD", "Credit Card", "Amazon", "refund"])
    
    # 2. Essentials
    transactions.append(["2026-01-02", "Apartment Rent", -1500.0, "USD", "Checking", "Apartment Management", "expense"])
    transactions.append(["2026-01-05", "City Water", -45.0, "USD", "Checking", "City Water", "expense"])
    transactions.append(["2026-01-06", "Edison Electric", -90.0, "USD", "Checking", "Edison Electric", "expense"])
    transactions.append(["2026-01-07", "Comcast Internet", -80.0, "USD", "Checking", "Comcast", "expense"])
    transactions.append(["2026-01-08", "Geico Auto Insurance", -120.0, "USD", "Checking", "Geico", "expense"])
    transactions.append(["2026-01-09", "AT&T Wireless", -75.0, "USD", "Checking", "AT&T", "expense"])
    for i in range(4):
        transactions.append([f"2026-01-{10+i*5:02d}", "Whole Foods", -random.uniform(50, 150), "USD", "Checking", "Whole Foods", "expense"])

    # 3. Discretionary
    transactions.append(["2026-01-02", "Netflix", -15.99, "USD", "Credit Card", "Netflix", "expense"])
    transactions.append(["2026-01-03", "Spotify", -10.99, "USD", "Credit Card", "Spotify", "expense"])
    transactions.append(["2026-01-12", "AMC Theatres", -35.0, "USD", "Credit Card", "AMC", "expense"])
    for i in range(5):
        transactions.append([f"2026-01-{random.randint(1, 28):02d}", "Starbucks", -random.uniform(5, 15), "USD", "Credit Card", "Starbucks", "expense"])
    transactions.append(["2026-01-15", "Steam Games", -59.99, "USD", "Credit Card", "Steam", "expense"])
    transactions.append(["2026-01-18", "Zara Clothing", -120.50, "USD", "Credit Card", "Zara", "expense"])
    
    # 4. Business expenses
    transactions.append(["2026-01-01", "Notion", -10.0, "USD", "Credit Card", "Notion", "expense"])
    transactions.append(["2026-01-02", "ChatGPT Plus", -20.0, "USD", "Credit Card", "OpenAI", "expense"])
    transactions.append(["2026-01-03", "GitHub", -4.0, "USD", "Credit Card", "GitHub", "expense"])
    transactions.append(["2026-01-04", "AWS", -45.67, "USD", "Credit Card", "AWS", "expense"])
    transactions.append(["2026-01-05", "Canva", -12.99, "USD", "Credit Card", "Canva", "expense"])
    transactions.append(["2026-01-06", "Adobe Creative Cloud", -54.99, "USD", "Credit Card", "Adobe", "expense"])
    transactions.append(["2026-01-07", "Namecheap Domain", -15.0, "USD", "Credit Card", "Namecheap", "expense"])
    transactions.append(["2026-01-08", "Staples Office", -35.0, "USD", "Credit Card", "Staples", "expense"])
    transactions.append(["2026-01-10", "Apple Store Hardware", -1200.0, "USD", "Credit Card", "Apple", "expense"])
    
    # 5. Investments/savings
    transactions.append(["2026-01-15", "Vanguard Deposit", -500.0, "USD", "Checking", "Vanguard", "transfer"])
    transactions.append(["2026-01-16", "Savings Transfer", -200.0, "USD", "Checking", "Savings", "transfer"])
    transactions.append(["2026-01-17", "Coinbase Crypto", -100.0, "USD", "Checking", "Coinbase", "transfer"])
    
    # 6. Anomalies
    # Duplicate charge (same date, merchant, amount)
    transactions.append(["2026-01-20", "Uber Rides", -25.50, "USD", "Credit Card", "Uber", "expense"])
    transactions.append(["2026-01-20", "Uber Rides", -25.50, "USD", "Credit Card", "Uber", "expense"])
    
    # Recurring subscription (Netflix already there, let's add past months for price spike and recurring)
    transactions.append(["2025-11-02", "Netflix", -15.99, "USD", "Credit Card", "Netflix", "expense"])
    transactions.append(["2025-12-02", "Netflix", -15.99, "USD", "Credit Card", "Netflix", "expense"])
    # Price spike (Netflix jumped to 20.99 in Feb)
    transactions.append(["2026-02-02", "Netflix", -20.99, "USD", "Credit Card", "Netflix", "expense"])
    
    # Unusually large one-off discretionary
    transactions.append(["2026-01-22", "Gucci Store", -850.0, "USD", "Credit Card", "Gucci", "expense"])
    
    # Suspicious unknown merchant
    transactions.append(["2026-01-25", "WWW.UNKNOWN-CHARGE.COM", -49.99, "USD", "Credit Card", "Unknown", "expense"])
    
    # Sudden bill increase (Comcast jumped)
    transactions.append(["2025-11-07", "Comcast Internet", -80.0, "USD", "Checking", "Comcast", "expense"])
    transactions.append(["2025-12-07", "Comcast Internet", -80.0, "USD", "Checking", "Comcast", "expense"])
    transactions.append(["2026-02-07", "Comcast Internet", -150.0, "USD", "Checking", "Comcast", "expense"])

    # Double charge from restaurant (duplicate)
    transactions.append(["2026-01-28", "Olive Garden", -65.20, "USD", "Credit Card", "Olive Garden", "expense"])
    transactions.append(["2026-01-28", "Olive Garden", -65.20, "USD", "Credit Card", "Olive Garden", "expense"])
    
    # Pad to 75+
    while len(transactions) < 80:
        day = random.randint(1, 28)
        merchants = [("McDonalds", -10.50), ("Shell Gas", -40.0), ("Target", -65.0), ("CVS Pharmacy", -22.0)]
        merchant, amount = random.choice(merchants)
        amount += random.uniform(-5, 5) # variance
        transactions.append([f"2026-01-{day:02d}", merchant, round(amount, 2), "USD", "Credit Card", merchant, "expense"])
        
    df = pd.DataFrame(transactions, columns=["date", "description", "amount", "currency", "account", "merchant", "transaction_type"])
    
    # Generate mock CSVs matching different patterns for tests, but save the main one
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/mock_transactions.csv", index=False)
    print(f"Generated {len(df)} mock transactions at data/mock_transactions.csv")

if __name__ == "__main__":
    generate_mock_data()
