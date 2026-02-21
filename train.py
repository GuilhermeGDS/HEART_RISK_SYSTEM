import os
import json
import numpy as np
import pandas as pd

DATA_PATH = os.path.join("data", "heart.csv")
MODEL_PATH = os.path.join("models", "model.json")

FEATURES = ["age","sex","cp","trestbps","chol","fbs","restecg","thalach","exang","oldpeak","slope","ca","thal"]
TARGET = "target"

def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

def standardize_fit(X):
    mu = X.mean(axis=0)
    sigma = X.std(axis=0)
    sigma[sigma == 0] = 1.0
    return mu, sigma

def standardize_transform(X, mu, sigma):
    return (X - mu) / sigma

def train_logreg_gd(X, y, lr=0.05, epochs=4000, l2=0.001):
    n, d = X.shape
    w = np.zeros(d, dtype=float)
    b = 0.0

    for _ in range(epochs):
        z = X @ w + b
        p = sigmoid(z)

        # gradientes (com L2)
        dw = (X.T @ (p - y)) / n + l2 * w
        db = np.sum(p - y) / n

        w -= lr * dw
        b -= lr * db

    return w, b

def predict_proba(X, w, b):
    return sigmoid(X @ w + b)

def metrics(y_true, y_prob, thr=0.5):
    y_pred = (y_prob >= thr).astype(int)
    acc = (y_pred == y_true).mean()

    # AUC simples (sem sklearn): ranking
    # Se der empate, é aproximação — suficiente para projeto acadêmico
    order = np.argsort(y_prob)
    y_sorted = y_true[order]
    cum_pos = np.cumsum(y_sorted)
    total_pos = cum_pos[-1]
    total_neg = len(y_sorted) - total_pos
    if total_pos == 0 or total_neg == 0:
        auc = 0.5
    else:
        auc = (cum_pos[y_sorted == 0].sum()) / (total_pos * total_neg)

    return float(acc), float(auc)

def main():
    os.makedirs("models", exist_ok=True)

    df = pd.read_csv(DATA_PATH)
    X = df[FEATURES].astype(float).to_numpy()
    y = df[TARGET].astype(int).to_numpy()

    # split simples
    rng = np.random.RandomState(42)
    idx = np.arange(len(X))
    rng.shuffle(idx)
    split = int(0.8 * len(X))
    train_idx, test_idx = idx[:split], idx[split:]

    X_train, y_train = X[train_idx], y[train_idx]
    X_test, y_test = X[test_idx], y[test_idx]

    mu, sigma = standardize_fit(X_train)
    X_train_s = standardize_transform(X_train, mu, sigma)
    X_test_s = standardize_transform(X_test, mu, sigma)

    w, b = train_logreg_gd(X_train_s, y_train, lr=0.05, epochs=5000, l2=0.001)

    prob = predict_proba(X_test_s, w, b)
    acc, auc = metrics(y_test, prob)

    print(f"Accuracy: {acc:.4f}")
    print(f"AUC (aprox): {auc:.4f}")

    model = {
        "features": FEATURES,
        "mu": mu.tolist(),
        "sigma": sigma.tolist(),
        "w": w.tolist(),
        "b": b,
        "threshold": 0.5
    }
    with open(MODEL_PATH, "w", encoding="utf-8") as f:
        json.dump(model, f, ensure_ascii=False, indent=2)

    print(f"Modelo salvo em: {MODEL_PATH}")

if __name__ == "__main__":
    main()
