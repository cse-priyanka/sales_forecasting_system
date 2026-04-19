from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd
import numpy as np
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor

app = Flask(__name__)
app.secret_key = "supersecretkey"
GLOBAL_STORAGE = {
    "data": {}
}
# =========================
# USER DATABASE (TEMP)
# =========================
users_db = {
    "admin": {
        "password": generate_password_hash("admin123"),
        "role": "admin",
        "status": "ACTIVE"
    }
}

# =========================
# LOGIN REQUIRED
# =========================
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return wrapper

def role_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if session.get("role") not in allowed_roles:
                return "Access Denied"
            return f(*args, **kwargs)
        return wrapper
    return decorator

# =========================
# HOME
# =========================
@app.route("/")
def home():
    return render_template("login.html")


# =========================
# REGISTER
# =========================
@app.route("/register_page")
def register_page():
    return render_template("register.html")


@app.route("/register", methods=["POST"])
def register():
    username = request.form.get("username")
    password = request.form.get("password")
    role = request.form.get("role", "viewer")

    if username in users_db:
        return "User already exists!"

    users_db[username] = {
        "password": generate_password_hash(password),
        "role": role,
        "status": "PENDING"   
    }

    return "Registration successful! Waiting for admin approval."


# =========================
# LOGIN
# =========================
@app.route("/login_page")
def login_page():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username")
    password = request.form.get("password")

    user = users_db.get(username)

    if user and check_password_hash(user["password"], password):

        if user.get("status") == "REJECTED":
            return "Your account was rejected by admin"

        if user.get("status") != "ACTIVE":
            return "Account not approved by admin yet!"
        
        session.clear()
        session["user"] = username
        session["role"] = user["role"]

        return redirect(url_for("dashboard"))

    return "Invalid Login!"


# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))

@app.route("/manage_users")
@login_required
def manage_users():
    if session.get("role") != "admin":
        return "Access Denied"

    return render_template("manage_users.html", users=users_db)

@app.route("/approve_user/<username>")
@login_required
def approve_user(username):
    if session.get("role") != "admin":
        return "Access Denied"

    if username in users_db:
        users_db[username]["status"] = "ACTIVE"

    return redirect(url_for("manage_users"))

@app.route("/delete_user/<username>")
@login_required
def delete_user(username):
    if session.get("role") != "admin":
        return "Access Denied"

    if username in users_db and username != "admin":
        del users_db[username]

    return redirect(url_for("manage_users"))

@app.route("/reject_user/<username>")
@login_required
def reject_user(username):
    if session.get("role") != "admin":
        return "Access Denied"

    if username in users_db and username != "admin":
        users_db[username]["status"] = "REJECTED"

    return redirect(url_for("manage_users"))

# =========================
# ROLE BASED DASHBOARD
# =========================
@app.route("/dashboard")
@login_required
def dashboard():
    username = session['user']
    role = session.get("role")

    global shared_data

    role = session.get("role")
    user = session.get("user")

    if role == "viewer":
        data = GLOBAL_STORAGE.get("shared", {})
    else:
        data = GLOBAL_STORAGE.get(user, {})

    template = "admin_dashboard.html"
    if role == "analyst":
        template = "analyst_dashboard.html"
    elif role == "viewer":
        template = "viewer_dashboard.html"

    return render_template(
        template,
        username=username,
        role=role,
        total_sales=data.get("total_sales", 0),
        avg_sales=data.get("avg_sales", 0),
        total_orders=data.get("total_orders", 0),
        has_data=data.get("has_data", False),
        trend_labels=data.get("trend_labels", []),
        trend_values=data.get("trend_values", []),
        predicted=data.get("predicted", []),
        store_labels=data.get("store_labels", []),
        store_values=data.get("store_values", []),
        accuracy=data.get("accuracy"),
        future=data.get("future", [])
    )
# =========================
# SALES DATA PAGE
# =========================
@app.route("/sales_data")
@login_required
def sales_data():
    data = session.get("uploaded_data")

    if data:
        df = pd.read_json(data)

        df.columns = df.columns.str.strip()

        # Convert to clean table
        table_data = df.head(10).to_dict(orient="records")
    else:
        table_data = []

    return render_template(
        "sales_data.html",
        table_data=table_data,
        has_data=len(table_data) > 0,
        role=session.get("role")
    )

# =========================
# PRODUCTS PAGE
# =========================
@app.route("/products")
@login_required
def products():
    data = session.get("uploaded_data")

    if data:
        df = pd.read_json(data)

        df.columns = df.columns.str.strip()
        df["Weekly_Sales"] = pd.to_numeric(df["Weekly_Sales"], errors="coerce")
        df = df.dropna(subset=["Weekly_Sales"])

        if "Store" in df.columns:
            grouped = df.groupby("Store")["Weekly_Sales"].sum().reset_index()

            labels = grouped["Store"].astype(str).tolist()
            values = grouped["Weekly_Sales"].round(2).tolist()
        else:
            labels = []
            values = []
    else:
        labels = []
        values = []

    return render_template(
        "products.html",
        labels=labels,
        values=values,
        has_data=bool(data),
        role=session.get("role")
    )


# =========================
# REPORTS PAGE
# =========================
@app.route("/reports")
@login_required
def reports():
    data = session.get("uploaded_data")

    if data:
        df = pd.read_json(data)

        df.columns = df.columns.str.strip()
        df["Weekly_Sales"] = pd.to_numeric(df["Weekly_Sales"], errors="coerce")
        df = df.dropna(subset=["Weekly_Sales"])

        # KPIs
        total_sales = round(df["Weekly_Sales"].sum(), 2)
        avg_sales = round(df["Weekly_Sales"].mean(), 2)
        max_sales = round(df["Weekly_Sales"].max(), 2)

        # 📅 Monthly Trend
        if "Date" in df.columns:
            df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
            df = df.dropna(subset=["Date"])

            df["Month"] = df["Date"].dt.strftime("%b")
            monthly = df.groupby("Month")["Weekly_Sales"].sum().reset_index()

            month_labels = monthly["Month"].tolist()
            month_values = monthly["Weekly_Sales"].tolist()
        else:
            month_labels = []
            month_values = []

        # 🏪 Store Performance
        if "Store" in df.columns:
            store_perf = df.groupby("Store")["Weekly_Sales"].sum().reset_index()
            store_perf = store_perf.to_dict(orient="records")
        else:
            store_perf = []

    else:
        total_sales = avg_sales = max_sales = 0
        month_labels = []
        month_values = []
        store_perf = []

    return render_template(
        "reports.html",
        total_sales=total_sales,
        avg_sales=avg_sales,
        max_sales=max_sales,
        month_labels=month_labels,
        month_values=month_values,
        store_perf=store_perf,
        has_data=bool(data),
        role=session.get("role")
    )


# =========================
# RESULT PAGE
# =========================
GLOBAL_STORAGE = {
    "data": {}
}

@app.route("/result_page")
@login_required
def forecasting():
    role = session.get("role")
    user = session.get("user")

    if role == "viewer":
        data = GLOBAL_STORAGE.get("shared", {})
    else:
        data = GLOBAL_STORAGE.get(user, {})

    return render_template(
        "result.html",
        actual=data.get("actual", []),
        predicted=data.get("predicted", []),
        future=data.get("future", []),
        accuracy=data.get("accuracy"),
        has_data=data.get("has_data", False),
        model_scores=data.get("model_scores", {}),
        best_model=data.get("best_model"),
        best_model_accuracy=data.get("best_model_accuracy"),
        role=session.get("role")
    )

# =========================
# UPLOAD & PREDICT
# =========================
@app.route("/upload", methods=["POST"])
@login_required
@role_required(["admin", "analyst"])
def upload():
    file = request.files["file"]

    if file.filename.endswith(".csv"):
        df = pd.read_csv(file)
    elif file.filename.endswith(".xlsx"):
        df = pd.read_excel(file)
    else:
        return "Unsupported file format"

    df.columns = df.columns.str.strip()

    session["uploaded_data"] = df.to_json()
    session["temp_data"] = df.to_json()
    return redirect("/select_columns")

@app.route("/select_columns")
@login_required
@role_required(["admin", "analyst"])
def select_columns():
    data = session.get("temp_data")

    if not data:
        return redirect("/dashboard")

    df = pd.read_json(data)
    columns = df.columns.tolist()

    return render_template("select_columns.html", columns=columns)

@app.route("/train_dynamic", methods=["POST"])
@login_required
@role_required(["admin", "analyst"])
def train_dynamic():

    data = session.get("temp_data")
    if not data:
        return redirect("/dashboard")

    df = pd.read_json(data)

    # =========================
    # TIME + LAG FEATURES (CRITICAL FIX)
    # =========================
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.sort_values("Date")

    # CREATE LAG FEATURES (THIS IS THE GAME CHANGER)
    if "Weekly_Sales" in df.columns:
        df["lag1"] = df["Weekly_Sales"].shift(1)
        df["lag2"] = df["Weekly_Sales"].shift(2)
        df["rolling_mean"] = df["Weekly_Sales"].rolling(3).mean()

    # REMOVE NaN rows created by lag
    df = df.dropna()

    # =========================
    # CLEAN DATE + TIME FEATURE
    # =========================
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.sort_values("Date")
        df["time_index"] = np.arange(len(df))
        df = df.drop(columns=["Date"])

    # =========================
    # USER INPUT
    # =========================
    target = request.form.get("target")
    features = request.form.getlist("features")

    # remove Date from features if accidentally selected
    features = [f for f in features if f != "Date"]

    if target not in df.columns:
        return f"Invalid target column: {target}"

    features = [f for f in features if f in df.columns]

    if len(features) == 0:
        return "No valid features selected"

    # ADD TIME FEATURE ALWAYS
    if "time_index" in df.columns and "time_index" not in features:
        features.append("time_index")

    # =========================
    # SPLIT DATA
    # =========================
    X = df[features].copy()
    y = df[target].copy()

    # =========================
    # CLEAN DATA
    # =========================
    X = pd.get_dummies(X)
    X = X.fillna(0)
    X = X.select_dtypes(include=[np.number])

    y = pd.to_numeric(y, errors="coerce").fillna(0)

    # =========================
    # TRAIN TEST SPLIT
    # =========================
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(random_state=42),
        "XGBoost": XGBRegressor()
    }

    model_scores = {}

    best_model = None
    best_score = -1
    best_model_name = ""

    for name, model in models.items():
        model.fit(X_train, y_train)
        score = model.score(X_test, y_test)

        model_scores[name] = round(score * 100, 2)

        if score > best_score:
            best_score = score
            best_model = model
            best_model_name = name

    accuracy = round(best_score * 100, 2)

    print("Best Model:", best_model_name)
    print("All Scores:", model_scores)

    # =========================
    # PREDICTION (ACTUAL)
    # =========================
    df_sorted = df.copy()

    X_all = pd.get_dummies(df_sorted[features])
    X_all = X_all.fillna(0)
    X_all = X_all.select_dtypes(include=[np.number])
    X_all = X_all.reindex(columns=X.columns, fill_value=0)

    predicted = best_model.predict(X_all).tolist()
    actual = df_sorted[target].tolist()

    # =========================
    # FUTURE PREDICTION FIX
    # =========================
    last_row = X.iloc[-1:].copy()
    future_preds = []

    for _ in range(10):
        pred = best_model.predict(last_row)[0]
        future_preds.append(float(pred))

        # SHIFT VALUES PROPERLY
        if "lag1" in last_row.columns and "lag2" in last_row.columns:
            last_row["lag2"] = last_row["lag1"]
            last_row["lag1"] = pred

        # UPDATE ROLLING MEAN CORRECTLY
        if "rolling_mean" in last_row.columns:
            last_row["rolling_mean"] = (last_row["lag1"] + last_row["lag2"] + pred) / 3
        if "time_index" in last_row.columns:
            last_row["time_index"] += 1

    global shared_data

    store_labels = []
    store_values = []

    if "Store" in df_sorted.columns:
        temp = df_sorted.groupby("Store")["Weekly_Sales"].sum().reset_index()
        store_labels = temp["Store"].tolist()
        store_values = temp["Weekly_Sales"].tolist()

    total_sales = float(df_sorted["Weekly_Sales"].sum())
    avg_sales = float(df_sorted["Weekly_Sales"].mean())
    total_orders = int(len(df_sorted))

    user = session["user"]
    GLOBAL_STORAGE[user] = {
    "trend_labels": list(range(len(df_sorted))),
    "trend_values": actual,
    "actual": actual,
    "predicted": predicted,
    "store_labels": store_labels,
    "store_values": store_values,
    "accuracy": accuracy,
    "future": future_preds,
    "has_data": True,
    "total_sales": total_sales,
    "avg_sales": avg_sales,
    "total_orders": total_orders,
    "model_scores": model_scores,
    "best_model": best_model_name,
    "best_model_accuracy": round(best_score * 100, 2)
    }
    GLOBAL_STORAGE["shared"] = GLOBAL_STORAGE[user]

# SAVE TO GLOBAL (VERY IMPORTANT)
    session.modified = True

    # =========================
    # RETURN
    # =========================
    return render_template(
    "result.html",
    actual=actual,
    predicted=predicted,
    future=future_preds,
    accuracy=accuracy,
    role=session.get("role"),
    model_scores=model_scores,
    best_model=best_model_name,
    best_model_accuracy=round(best_score * 100, 2)
)

@app.route("/reset_dashboard")
@login_required
def reset_dashboard():
    global shared_data

    # reset ONLY dashboard data
    GLOBAL_STORAGE["data"] = {
    "trend_labels": [],
    "trend_values": [],
    "store_labels": [],
    "store_values": [],
    "accuracy": None,
    "future": [],
    "actual": [],
    "predicted": [],
    "total_sales": 0,
    "avg_sales": 0,
    "total_orders": 0,
    "has_data": False,
    "model_scores": {},
    "best_model": None,
    "best_model_accuracy": None
    }

    session.pop("uploaded_data", None)
    session.pop("temp_data", None)

    return redirect("/dashboard")
# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    app.run(
        debug=True,
        port=5001,
        use_reloader=False
    )