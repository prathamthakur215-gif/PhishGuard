# 🛡️ PhishGuard

**AI-Powered Phishing URL Detection Platform**

PhishGuard is a full-stack machine learning application that analyzes URLs and estimates whether they are **legitimate or potentially phishing**.

The platform combines a **Random Forest classifier**, **FastAPI backend**, **React frontend**, and **SQLite database** to provide real-time URL scanning, phishing-risk scores, suspicious URL signals, security recommendations, scan history, and analytics.

> **Check before you click.**

---

## ✨ Features

- 🔍 Real-time URL phishing detection
- 🤖 Random Forest machine learning classifier
- 📊 Phishing probability and risk level
- ⚠️ Suspicious URL signal detection
- 🛡️ Security recommendations
- 📈 Live scan analytics dashboard
- 🕒 Persistent scan history
- 🗑️ Clear-history functionality
- 📱 Responsive React interface
- ⚡ FastAPI REST API
- 💾 SQLite database

---

## 📊 Model Performance

The production model was evaluated on a held-out 20% test split.

| Metric | Score |
|---|---:|
| Accuracy | **94.91%** |
| Precision (Phishing) | **96.19%** |
| Recall (Phishing) | **91.75%** |
| F1 Score | **93.92%** |
| ROC-AUC | **97.66%** |

### Confusion Matrix

| | Predicted Legitimate | Predicted Phishing |
|---|---:|---:|
| **Actual Legitimate** | 26,236 | 734 |
| **Actual Phishing** | 1,666 | 18,523 |

The model was tested on **47,159 held-out URLs**.

---

## 🧠 Machine Learning

PhishGuard uses a **Random Forest Classifier** trained using reproducible structural URL features.

The production model uses 12 features:

- Domain length
- Domain represented as an IP address
- TLD length
- Number of subdomains
- Presence of URL obfuscation
- Number of obfuscated characters
- Obfuscation ratio
- Number of digits
- Number of `=` characters
- Number of `?` characters
- Number of `&` characters
- HTTPS usage

### Why only 12 features?

An initial model used 18 URL features and achieved **99.75% held-out accuracy**.

However, validation of the production feature-extraction pipeline showed that several dataset features could not be reproduced reliably from new URLs.

Rather than deploying a higher-scoring model with inconsistent production inputs, PhishGuard V2 was retrained using only features that could be reproduced reliably.

This reduced held-out accuracy to **94.91%**, but created a more consistent end-to-end inference pipeline.

---

## 📚 Dataset

The project uses the **PhiUSIIL Phishing URL Dataset** from the UCI Machine Learning Repository.

**Dataset size:** 235,795 URLs

| Class | Records |
|---|---:|
| Legitimate | 134,850 |
| Phishing | 100,945 |

The original dataset uses:

```text
1 = Legitimate
0 = Phishing
```

For PhishGuard, the target was transformed internally to:

```text
0 = Legitimate
1 = Phishing
```

This makes phishing the positive class when calculating precision, recall, F1 score, and other classification metrics.

The raw dataset is **not included in this repository**.

Dataset source:  
https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset

---

## ⚙️ How PhishGuard Works

```text
User enters URL
       │
       ▼
URL Feature Extraction
       │
       ▼
12 Structural Features
       │
       ▼
Random Forest Classifier
       │
       ▼
Phishing Probability
       │
       ├── LOW RISK
       ├── MEDIUM RISK
       └── HIGH RISK
       │
       ▼
Security Signals + Recommendation
       │
       ▼
Save Scan to Database
       │
       ▼
Dashboard & Scan History
```

---

## 🏗️ Architecture

```text
┌───────────────────────────┐
│       React Frontend      │
│                           │
│ Scanner • Dashboard       │
│ Risk Analysis • History   │
└─────────────┬─────────────┘
              │
              │ REST API
              ▼
┌───────────────────────────┐
│       FastAPI Backend     │
│                           │
│ Feature Extraction        │
│ Prediction API            │
│ Analytics API             │
└───────┬───────────┬───────┘
        │           │
        ▼           ▼
┌──────────────┐  ┌──────────────┐
│Random Forest │  │    SQLite    │
│   Model      │  │   Database   │
└──────────────┘  └──────────────┘
```

---

## 🛠️ Tech Stack

### Machine Learning
- Python
- Scikit-learn
- Pandas
- Joblib
- Random Forest

### Backend
- FastAPI
- Pydantic
- SQLAlchemy
- SQLite
- Uvicorn

### Frontend
- React
- Vite
- JavaScript
- CSS

---

## 📁 Project Structure

```text
PhishGuard/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   └── feature_extractor.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── ml/
│   ├── models/
│   │   └── phishing_url_model_v2.joblib
│   │
│   └── training/
│       ├── inspect_data.py
│       ├── train_url_model.py
│       └── train_url_model_v2.py
│
├── tests/
│   └── validate_extractor.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Running PhishGuard Locally

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd PhishGuard
```

### 2. Install Python dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Start the FastAPI backend

```bash
python -m uvicorn backend.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 4. Start the React frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

```text
http://localhost:5173
```

---

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | API/model information |
| `POST` | `/scan` | Analyze a URL |
| `GET` | `/history` | Retrieve recent scans |
| `GET` | `/stats` | Retrieve dashboard statistics |
| `DELETE` | `/history` | Clear scan history |

### Example request

```json
{
  "url": "https://www.google.com"
}
```

### Example response

```json
{
  "url": "https://www.google.com",
  "result": "LEGITIMATE",
  "phishing_probability": 2.61,
  "risk_level": "LOW"
}
```

---

## 🔐 Privacy & Safety

PhishGuard performs structural analysis on the URL supplied by the user.

The current version does **not need to open or execute the destination webpage** to generate its machine-learning prediction.

Users should paste the complete URL including:

```text
http://
```

or:

```text
https://
```

PhishGuard does not automatically assume a protocol because HTTPS usage is one of the model features.

---

## ⚠️ Limitations

PhishGuard is a machine-learning risk assessment tool and **not a replacement for professional cybersecurity systems**.

The classifier can produce both:

- **False positives** — legitimate URLs classified as phishing
- **False negatives** — phishing URLs classified as legitimate

A low phishing-risk score does not guarantee that a website is safe.

The model is also influenced by the characteristics and distribution of its training dataset, so performance on URLs from different real-world distributions may differ from the reported held-out test results.

---

## 🔮 Future Improvements

- External-dataset validation
- Explainable AI / SHAP analysis
- Additional domain intelligence
- Improved phishing-recall optimization
- User authentication
- PostgreSQL production database
- Browser extension
- Batch URL scanning
- Threat intelligence integrations
- Production deployment

---

## 👨‍💻 Author

**Pratham Thakur**

B.Tech Computer Science Engineering — Artificial Intelligence & Machine Learning

---

## 📄 Disclaimer

PhishGuard was developed for educational, research, and portfolio purposes.

Predictions should be treated as **risk indicators rather than definitive security verdicts**.