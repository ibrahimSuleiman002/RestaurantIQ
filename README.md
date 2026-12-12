# RestaurantIQ 🍽️

**A Modern Restaurant Management System**

RestaurantIQ is a restaurant management application built with Python, Streamlit, and Supabase. It provides a centralized platform for managing restaurant operations, monitoring business activities, and organizing essential restaurant data.

## Features

- **Dashboard:** Monitor restaurant operations and key business metrics.
- **Order Management:** Organize and track customer orders.
- **Menu Management:** Manage restaurant menu items.
- **Table Management:** Organize restaurant tables.
- **Inventory Management:** Track restaurant stock.
- **Payment Management:** Manage payment records.
- **Staff Management:** Organize staff information.
- **Reporting:** Access restaurant performance reports.

## Tech Stack

- Python
- Streamlit
- Supabase
- SQL

## Project Structure

```text
RestaurantIQ/
├── app.py
├── database/
│   ├── db.py
│   └── supabase_client.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/ibrahimSuleiman002/RestaurantIQ.git
```

2. Navigate into the project:

```bash
cd RestaurantIQ
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Configure your Supabase credentials using the required environment variables or Streamlit secrets.

7. Run the application:

```bash
streamlit run app.py
```

## Project Status

Active development.

## Author

**Ibrahim Khalil Suleiman**

GitHub: [@ibrahimSuleiman002](https://github.com/ibrahimSuleiman002)
## Dashboard Preview

![RestaurantIQ Dashboard](screenshots/image.png)