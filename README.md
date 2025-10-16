# 🛍️ E-Commerce Data Generator

A complete, reproducible system for generating, exploring, and distributing synthetic **e-commerce datasets** — including **users**, **products**, and **orders**.

This project is ideal for **data science courses**, **SQL/ETL exercises**, and **machine learning prototypes**.
It includes a **data generation notebook**, a **utility module** (`functions.py`), and an interactive **Streamlit app** for creating per-student subsets.

---

## 📂 Repository Structure

```
ecommerce-data-generator/
│
├── generate_data.ipynb             # Jupyter notebook generating full datasets (users, products, orders)
│
├── functions.py                    # Core logic: data generation, deterministic subsampling, SQL helpers
├── constants.py                    # Polish names, price ranges, category templates, etc.
│
├── streamlit_app.py                # User-friendly Streamlit interface for sampling/export
├── data/orders_.csv                # Example orders dataset (optional, generated from notebook)
│
├── requirements.txt                # Python dependencies
└── README.md                       # You are here ❤️
```

---

## ✨ Key Features

### 🧱 Synthetic Data Generator

* Generates **users**, **products**, and **orders** in a realistic Polish e-commerce context.
* Uses Polish names, cities, and proper surname gender inflection (*Kowalski → Kowalska*).
* Includes category-based pricing models for authentic price ranges.

### 🎯 Deterministic Subsampling

* Produces **student-specific subsets** of orders based on `student_id`.
* Stable across machines and runs (SHA-256 seeding ensures reproducibility).
* Ideal for distributing unique SQL assignments or ML tasks per student.

### 🧠 SQL Export Utilities

* `df_to_sql_create_table(df, table_name)` → generates a CREATE TABLE schema.
* `df_to_sql_insert_statements(df, table_name)` → outputs portable SQL INSERT statements.

### 💻 Streamlit Web App

* Simple web interface for instructors and students.
* Input `student_id` → instantly preview, download CSV, or export SQL statements.
* Fully deterministic — the same inputs always yield the same subset.

---

## 🪄 Example Workflow

### 1️⃣ Generate the full dataset

Run the notebook:

```bash
jupyter notebook notebooks/generate_data.ipynb
```

It will produce three CSVs:

* `users_pl.csv`
* `products_pl.csv`
* `orders_pl.csv`

---

### 2️⃣ Launch the Streamlit app

```bash
streamlit run streamlit_app.py
```

You’ll see a simple form:

| Field                    | Description                                  |
| :----------------------- | :------------------------------------------- |
| **student_id**           | Integer seed used for deterministic sampling |
| **n** / **frac**         | Fixed row count or fraction (e.g. 0.1 = 10%) |
| **Output format**        | Preview table / Download CSV / Download SQL  |
| **Include CREATE TABLE** | Adds table definition before INSERTs         |

The app lets you:

* 🔍 Preview the subset directly,
* 📁 Download it as a CSV,
* 🧱 Export it as SQL insert statements (for exercises or database labs).

---

### 3️⃣ Example Output

**SQL mode example:**

```sql
CREATE TABLE orders_subset (
  id INTEGER,
  status VARCHAR,
  order_date TIMESTAMP,
  product_id INTEGER,
  user_id VARCHAR,
  quantity INTEGER,
  "delivery method" VARCHAR
);

INSERT INTO orders_subset (id, status, order_date, product_id, user_id, quantity, "delivery method")
VALUES (2734892830, 'PAID', '2023-09-21', 10124455, '8c1xw9afL3T2', 2, 'courier');
```

**CSV mode example:**

```
id,status,order_date,product_id,user_id,quantity,delivery method
2734892830,PAID,2023-09-21,10124455,8c1xw9afL3T2,2,courier
```

---

## 🧩 Core Concepts

| Concept               | Description                                                                    |
| :-------------------- | :----------------------------------------------------------------------------- |
| **Reproducibility**   | Achieved through SHA-256 seeded sampling based on `student_id`.                |
| **Realism**           | Polish names, categories, price logic per product type.                        |
| **Scalability**       | You can generate any dataset size; all operations are vectorized with pandas.  |
| **SQL Compatibility** | Generated data is 100% ready for SQL import (SQLite, PostgreSQL, MySQL, etc.). |

---

## 🧰 Tech Stack

* **Python 3.10+**
* **Pandas** — Data manipulation and generation
* **Streamlit** — Web app interface
* **Jupyter** — Data generation notebook
* **Hashlib / Math** — Deterministic randomization
* **Decimal** — Controlled rounding for prices

---

## ⚙️ Installation

```bash
git clone https://github.com/<your-username>/ecommerce-data-generator.git
cd ecommerce-data-generator
pip install -r requirements.txt
```

Then either:

* Generate data via notebook, **or**
* Use the built-in Streamlit sampler.

---

## 🧪 Determinism Guarantee

> Same dataset + same `student_id` + same parameters
> → always identical output

That means you can safely:

* regenerate subsets anytime,
* re-grade assignments consistently,
* or share reproducible tasks between instructors.

---

## 🖼️ Screenshots

|                         App Form                        |                     SQL Export                    |
| :-----------------------------------------------------: | :-----------------------------------------------: |
| ![Streamlit Form Screenshot](docs/img/form_example.png) | ![SQL Export Screenshot](docs/img/sql_output.png) |

*(You can add screenshots to `docs/img/` to make this section visible on GitHub.)*

---

## 👤 Author

**Jakub Zalewski**
📍 Warsaw, Poland
💼 Data Scientist @ Adform / Mentor @ Future Collars
🎓 Passionate about data, teaching, and building realistic educational tools
🎸 Musician at *Chica Moustache*

---

## 🧾 License

MIT License © 2025 Jakub Zalewski
Free to use, modify, and share with attribution.