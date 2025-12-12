import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from sklearn.datasets import load_iris
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import MinMaxScaler

# Output folder
OUTPUT_DIR = r'C:\Users\User\Desktop\2040\iris\outputs'
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_scaled():
    """Load iris data and scale features"""
    data = load_iris()
    X = pd.DataFrame(data.data, columns=data.feature_names)
    scaler = MinMaxScaler()
    Xs = scaler.fit_transform(X)
    y = data.target
    return Xs, y, data

def run_kmeans(X, y, k):
    """Run KMeans clustering and compute ARI"""
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    preds = km.fit_predict(X)
    ari = adjusted_rand_score(y, preds)
    return km, preds, ari

def elbow_curve(X):
    """Plot elbow curve for KMeans"""
    inertias = []
    Ks = range(1, 7)
    for k in Ks:
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        km.fit(X)
        inertias.append(km.inertia_)
    plt.figure()
    plt.plot(list(Ks), inertias, marker='o')
    plt.xlabel('k')
    plt.ylabel('Inertia')
    plt.title('Elbow Curve')
    plt.savefig(os.path.join(OUTPUT_DIR, 'iris_elbow.png'), dpi=200)
    plt.close()

def visualize_clusters(X, preds):
    """Visualize clusters using petal length vs petal width"""
    plt.figure()
    plt.scatter(X[:, 2], X[:, 3], c=preds, cmap='tab10', edgecolor='k')
    plt.xlabel('Petal length (scaled)')
    plt.ylabel('Petal width (scaled)')
    plt.title('KMeans clusters (petal length vs width)')
    plt.savefig(os.path.join(OUTPUT_DIR, 'iris_clusters_petal.png'), dpi=200)
    plt.close()

if __name__ == "__main__":
    Xs, y, data = load_scaled()

    # KMeans with k=3
    km3, preds3, ari3 = run_kmeans(Xs, y, 3)
    print("ARI for k=3:", ari3)

    # KMeans with k=2 and k=4
    km2, p2, ari2 = run_kmeans(Xs, y, 2)
    km4, p4, ari4 = run_kmeans(Xs, y, 4)
    print("ARI k=2:", ari2, "k=4:", ari4)

    # Plots
    elbow_curve(Xs)
    visualize_clusters(Xs, preds3)
