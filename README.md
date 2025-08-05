# Credit Approval System - Internship Assignment

## Project Overview
This is a backend Credit Approval System built using **Django 4+**, **Django Rest Framework**, **PostgreSQL**, and **Docker**. It handles customer registration, loan eligibility checks, loan creation, and loan data retrieval.

---

## Tech Stack
- Python 3.10
- Django 4+
- Django Rest Framework (DRF)
- PostgreSQL 14
- Docker & Docker Compose

---

## Folder Structure
credit_approval_system/
├── Dockerfile
├── docker-compose.yml
├── backend/
│ ├── manage.py
│ ├── requirements.txt
│ ├── config/
│ │ ├── init.py
│ │ ├── settings.py
│ │ ├── urls.py
│ │ ├── wsgi.py
│ │ └── asgi.py
│ └── credit_app/
│ ├── init.py
│ ├── models.py
│ ├── views.py
│ ├── urls.py
│ └── serializers.py
└── data/
├── customer_data.xlsx
└── loan_data.xlsx



## Running the Project Locally

### Prerequisites:
- Docker Desktop Installed and Running
- Docker Compose Installed

---

### Run Commands:
1. Clone the repository or unzip the assignment.
2. Navigate to the project directory:
   ```bash
   cd credit_approval_system



3.Build and Run the containers:

docker-compose up --build

4.Apply Database Migrations:

docker-compose exec web python manage.py migrate

API Endpoints


Endpoint	Method	Description
/register	POST	Register a new customer
/check-eligibility	POST	Check loan eligibility for a customer
/create-loan	POST	Approve & create a new loan
/view-loan/<loan_id>	GET	View specific loan details
/view-loans/<customer_id>	GET	View all loans for a customer


Testing with Postman


1.Open Postman App.

2.Import the Credit_Approval_System.postman_collection.json.

3.Test all API endpoints locally on:
http://localhost:8000/


The project uses background tasks for data ingestion (not covered in this MVP).

The API uses a compound interest formula for EMI calculations.

Ensure Docker is fully running before executing commands.

