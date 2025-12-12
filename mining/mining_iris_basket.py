import pandas as pd
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import classification_report, accuracy_score
import matplotlib.pyplot as plt
import os
import random
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules

# Output directory 
output_dir = r'C:\Users\User\Desktop\2040\mining\outputs'
os.makedirs(output_dir, exist_ok=True)

def load_and_split():
    data = load_iris()
    X = data.data
    y = data.target
    feature_names = data.feature_names
    target_names = data.target_names
    return train_test_split(X, y, test_size=0.2, random_state=42, stratify=y), feature_names, target_names

if __name__ == "__main__":
    (X_train, X_test, y_train, y_test), feature_names, target_names = load_and_split()

    # Decision Tree
    dt = DecisionTreeClassifier(random_state=42)
    dt.fit(X_train, y_train)
    y_pred_dt = dt.predict(X_test)
    print("Decision Tree Classification Report:")
    print(classification_report(y_test, y_pred_dt, target_names=target_names))

    # Plot tree
    plt.figure(figsize=(12,8))
    plot_tree(dt, feature_names=feature_names, class_names=target_names, filled=True)
    plt.savefig(os.path.join(output_dir, 'decision_tree_iris.png'), dpi=200)
    plt.close()

    # K-Nearest Neighbors 
    knn = KNeighborsClassifier(n_neighbors=5)
    knn.fit(X_train, y_train)
    y_pred_knn = knn.predict(X_test)
    print("KNN Classification Report:")
    print(classification_report(y_test, y_pred_knn, target_names=target_names))

    # Accuracy Comparison
    acc_dt = accuracy_score(y_test, y_pred_dt)
    acc_knn = accuracy_score(y_test, y_pred_knn)
    print(f"Accuracy -> Decision Tree: {acc_dt:.4f}, KNN: {acc_knn:.4f}")

#apriori_basket

# Set random seed for reproducibility
random.seed(42)

# Item pool 
items_pool = [
    'milk','bread','beer','diapers','eggs','cheese','butter','soda','cereal','chocolate',
    'apple','banana','chicken','rice','pasta','tomato','lettuce','yogurt','coffee','tea'
]

# Generate synthetic transactions 
def gen_transactions(n_trans=50):
    transactions = []
    for _ in range(n_trans):
        basket_size = random.randint(3,8)
        basket = random.sample(items_pool, basket_size)
        # Inject pattern: if 'diapers' bought, 50% chance of 'beer'
        if 'diapers' in basket and random.random() < 0.5:
            if 'beer' not in basket:
                basket.append('beer')
        transactions.append(basket)
    return transactions

# Main 
if __name__ == "__main__":
    # Generate transactions
    transactions = gen_transactions(50)

    # Transform into one-hot encoded DataFrame
    te = TransactionEncoder()
    te_ary = te.fit(transactions).transform(transactions)
    df = pd.DataFrame(te_ary, columns=te.columns_)

    # Frequent itemsets 
    frequent_itemsets = apriori(df, min_support=0.2, use_colnames=True)

    # Association rules 
    rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=0.5)
    rules_sorted = rules.sort_values('lift', ascending=False)

    # Print top 5 rules by lift 
    print("Top 5 rules by lift:")
    print(rules_sorted.head(5)[['antecedents','consequents','support','confidence','lift']])

    # Save rules to CSV
    rules_sorted.to_csv(os.path.join(output_dir, 'apriori_rules.csv'), index=False)
