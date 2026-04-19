# 📊 Sales Forecasting Web App

A Flask-based Sales Forecasting Web Application that uses Machine Learning models to predict future sales with role-based access control and interactive dashboards.

---

## 🚀 Project Features

### 👤 User Management
- Role-based access:
  - Admin
  - Analyst
  - Viewer
- User registration & login
- Admin approval system

### 📂 Data Handling
- Upload CSV/Excel datasets
- Dynamic feature & target selection
- Automatic preprocessing

### 🤖 Machine Learning Models
- Linear Regression
- Random Forest
- XGBoost
- Automatic best model selection

### 📈 Forecasting & Analytics
- Actual vs Predicted graph
- Future predictions (next 10 steps)
- Model accuracy comparison
- KPI Dashboard:
  - Total Sales
  - Average Sales
  - Total Orders

### 📊 Visualization
- Interactive charts using Chart.js
- Store-wise sales (Pie chart)
- Trend analysis

---

## 🧑‍💻 Tech Stack

### Backend
- Python (Flask)

### Machine Learning
- Scikit-learn
- XGBoost

### Data Processing
- Pandas
- NumPy

### Frontend
- HTML
- CSS
- JavaScript (Chart.js)

---

## 📁 Project Structure

```
sales_forecasting_system/
│
├── static/
├── templates/
├── data/
│
├── app.py
├── train.py
├── requirements.txt
```

---

## ⚙️ How to Run

### 1️⃣ Clone Repository

git clone https://github.com/cse-priyanka/sales_forecasting_system.git

### 2️⃣ Navigate to Folder

cd sales_forecasting_system

### 3️⃣ Install Dependencies

pip install -r requirements.txt

### 4️⃣ Run Application

python app.py

### 5️⃣ Open in Browser

http://127.0.0.1:5001

---

## 🔄 Application Workflow

1. User logs in (Admin / Analyst / Viewer)
2. Upload dataset (Admin/Analyst)
3. Select features & target
4. Train ML models
5. Best model selected automatically
6. View:
   - Predictions
   - Forecast graph
   - KPIs
   - Reports

---

## 🚀 Future Enhancements

- Database integration (MySQL / MongoDB)
- Model saving & loading
- Advanced time-series models (ARIMA, LSTM)
- Export reports (PDF/Excel)
- UI improvements

---

## 🎯 Learning Outcomes

- End-to-end ML pipeline integration
- Flask web development
- Role-based authentication
- Data visualization
- Model comparison & evaluation

---

## 📌 Use Case

- Academic mini project
- ML + Web development practice

---

## ✨ Author

Priyanka  

GitHub: https://github.com/cse-priyanka
