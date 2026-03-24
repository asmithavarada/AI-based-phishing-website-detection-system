import pandas as pd
import pickle
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split

# 1. Load phishing dataset (already features)
data = pd.read_csv("DataFiles/phishing.csv")
print("")

# 2. Separate features and label
X = data.drop(columns=["class", "Index"], errors="ignore")
y = data["class"]

# 3. Train-test split
X_train,X_test,y_train,y_test=train_test_split(
    X,y,test_size=0.2,random_state=42
)
#4.Train model
model = GradientBoostingClassifier()
model.fit(X_train, y_train)

# 5. Save model
with open("newmodel.pkl", "wb") as f:
    pickle.dump(model, f)

print("✅ Model trained and saved as newmodel.pkl")
