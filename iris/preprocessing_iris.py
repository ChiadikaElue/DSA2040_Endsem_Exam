import pandas as pd
import numpy as np
from sklearn.datasets import load_iris
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
import seaborn as sns
import os

sns.set(style='whitegrid')

# Ensure output folder exists
OUTPUT_DIR = r'C:\Users\User\Desktop\2040\outputs'
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_and_prepare():
    """Load iris dataset and add species names"""
    data = load_iris()
    X = pd.DataFrame(data.data, columns=data.feature_names)
    y = pd.Series(data.target, name='species')
    
    # Map target numbers to names
    target_map = dict(zip(range(len(data.target_names)), data.target_names))
    y_named = y.map(target_map)

    df = X.copy()
    df['species'] = y_named
    return df

def preprocess(df):
    """Check for missing values, scale features, encode labels"""
    # Check missing
    missing = df.isnull().sum()
    print("Missing per column:\n", missing)

    # MinMax scaling
    scaler = MinMaxScaler()
    features = df.columns[:-1]  
    df_scaled = df.copy()
    df_scaled[features] = scaler.fit_transform(df[features])

    # Encode label 
    le = LabelEncoder()
    df_scaled['species_enc'] = le.fit_transform(df_scaled['species'])
    return df_scaled, scaler, le

def explore(df_scaled):
    """Generate visualizations"""
    print(df_scaled.describe())

    # Pairplot
    sns.pairplot(df_scaled, hue='species', vars=df_scaled.columns[:4])
    plt.savefig(os.path.join(OUTPUT_DIR, 'iris_pairplot.png'), dpi=200)
    plt.close()

    # Correlation heatmap
    plt.figure()
    sns.heatmap(df_scaled.iloc[:, :4].corr(), annot=True)
    plt.savefig(os.path.join(OUTPUT_DIR, 'iris_corr_heatmap.png'), dpi=200)
    plt.close()

    # Boxplots for outliers
    df_scaled.iloc[:, :4].plot(kind='box', subplots=True, layout=(2,2), figsize=(10,6))
    plt.savefig(os.path.join(OUTPUT_DIR, 'iris_boxplots.png'), dpi=200)
    plt.close()

def split_data(df_scaled):
    """Split data into train and test sets"""
    X = df_scaled.iloc[:, :4]
    y = df_scaled['species_enc']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    return X_train, X_test, y_train, y_test

if __name__ == "__main__":
    df = load_and_prepare()
    df_scaled, scaler, le = preprocess(df)
    explore(df_scaled)
    X_train, X_test, y_train, y_test = split_data(df_scaled)
    print("Train/test sizes:", X_train.shape, X_test.shape)
