import re

def clean_description(description):
    return re.sub(r"[^a-z0-9 ]", " ", str(description).lower()).strip()

def categorize_description(description):
    text = clean_description(description)
    rules = {
        "Food": ["food", "restaurant", "pizza", "coffee", "grocery", "lunch", "dinner", "swiggy", "zomato"],
        "Transport": ["uber", "ola", "taxi", "fuel", "petrol", "bus", "train", "metro"],
        "Shopping": ["amazon", "clothes", "shopping", "mall", "shoes", "flipkart"],
        "Bills": ["electricity", "internet", "mobile", "water", "bill", "recharge"],
        "Entertainment": ["movie", "cinema", "netflix", "game", "music"],
        "Education": ["book", "course", "college", "school", "exam", "tuition"],
        "Healthcare": ["doctor", "medicine", "hospital", "pharmacy", "medical"]
    }
    for category, words in rules.items():
        if any(word in text for word in words):
            return category
    return "Other"
