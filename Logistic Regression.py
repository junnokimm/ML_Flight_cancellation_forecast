import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import numpy as np
from sklearn.metrics import classification_report

train_path = r"C:\Users\김세원\Desktop\machine learning\13팀_빠니보틀\2022_2024_learning_file.csv"
test_path = r"C:\Users\김세원\Desktop\machine learning\13팀_빠니보틀\2025_test_file.csv"

train = pd.read_csv(train_path, encoding='utf-8-sig')
test = pd.read_csv(test_path, encoding='cp949')

train['출발시'] = train['예정출발'].apply(lambda x: int(str(x).split(':')[0]))
test['출발시'] = test['예정출발'].apply(lambda x: int(str(x).split(':')[0]))

drop_cols = ['날짜', '항공편명', '예정출발', '실제출발', '지연/결항사유']
train = train.drop(columns=drop_cols)
test = test.drop(columns=drop_cols)

categorical_cols = ['항공사', '도착지']
encoders = {}

for col in categorical_cols:
    le = LabelEncoder()
    train[col] = le.fit_transform(train[col])
    test[col] = test[col].apply(lambda x: x if x in le.classes_ else '기타')
    if '기타' not in le.classes_:
        le.classes_ = np.append(le.classes_, '기타')
    test[col] = le.transform(test[col])
    encoders[col] = le

X_train = train.drop(columns=['결항여부'])
y_train = train['결항여부']

X_test = test.drop(columns=['결항여부'])
y_test = test['결항여부']

model = LogisticRegression(class_weight='balanced', random_state=42, max_iter=1000)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print(classification_report(y_test, y_pred, target_names=['비결항', '결항']))