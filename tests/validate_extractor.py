import pandas as pd
import sys
import os
import pandas as pd

# Add the PhishGuard root folder to Python's import path
sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)



from backend.feature_extractor import extract_url_features


DATA_PATH = "data/raw/PhiUSIIL_Phishing_URL_Dataset.csv"


# ==========================================
# 1. LOAD DATASET
# ==========================================

df = pd.read_csv(DATA_PATH)

print("Dataset loaded:", len(df), "URLs")


# ==========================================
# 2. FEATURES TO VERIFY
# ==========================================

features = [
    "URLLength",
    "DomainLength",
    "IsDomainIP",
    "TLDLength",
    "NoOfSubDomain",
    "HasObfuscation",
    "NoOfObfuscatedChar",
    "ObfuscationRatio",
    "NoOfLettersInURL",
    "LetterRatioInURL",
    "NoOfDegitsInURL",
    "DegitRatioInURL",
    "NoOfEqualsInURL",
    "NoOfQMarkInURL",
    "NoOfAmpersandInURL",
    "NoOfOtherSpecialCharsInURL",
    "SpacialCharRatioInURL",
    "IsHTTPS"
]


# ==========================================
# 3. SAMPLE 1000 URLS
# ==========================================

sample = df.sample(
    n=1000,
    random_state=42
)


# ==========================================
# 4. COMPARE FEATURES
# ==========================================

results = {
    feature: {
        "matches": 0,
        "total": 0
    }
    for feature in features
}


for _, row in sample.iterrows():

    extracted = extract_url_features(
        row["URL"]
    )

    for feature in features:

        original = row[feature]
        calculated = extracted[feature]

        # Floats need tolerance because of rounding
        if isinstance(original, float):

            match = abs(
                original - calculated
            ) < 0.001

        else:

            match = original == calculated

        results[feature]["total"] += 1

        if match:
            results[feature]["matches"] += 1


# ==========================================
# 5. PRINT RESULTS
# ==========================================

print("\n====================================")
print("FEATURE EXTRACTOR VALIDATION")
print("====================================\n")


for feature in features:

    matches = results[feature]["matches"]
    total = results[feature]["total"]

    accuracy = (
        matches / total
    ) * 100

    print(
        f"{feature:32} "
        f"{accuracy:6.2f}%"
    )