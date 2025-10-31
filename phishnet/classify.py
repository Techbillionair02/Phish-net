
# Placeholder for optional ML classifier (e.g., logistic regression).
# You can extract features to a DataFrame and train a model here, then
# compare to the rule-based baseline.
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

def train_baseline(df: pd.DataFrame):
    # Expect df with numeric features and 'y' label in {"SAFE","SUSPICIOUS","PHISHING"}.
    # Minimal example: map to 0/1 (phish vs not) for a quick baseline.
    df = df.copy()
    df["y_bin"] = (df["y"].isin(["SUSPICIOUS", "PHISHING"])).astype(int)
    X = df.drop(columns=["y", "y_bin"])
    y = df["y_bin"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)
    clf = LogisticRegression(max_iter=1000)
    clf.fit(X_train, y_train)
    report = classification_report(y_test, clf.predict(X_test), output_dict=False)
    return clf, report
