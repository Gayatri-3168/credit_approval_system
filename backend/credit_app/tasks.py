import pandas as pd
from .models import Customer, Loan
from django.utils.timezone import now
from datetime import timedelta

def load_initial_data():
    customer_df = pd.read_excel('/app/data/customer_data.xlsx')
    loan_df = pd.read_excel('/app/data/loan_data.xlsx')

    for _, row in customer_df.iterrows():
        Customer.objects.update_or_create(
            phone_number=row['phone_number'],
            defaults={
                'first_name': row['first_name'],
                'last_name': row['last_name'],
                'monthly_salary': row['monthly_salary'],
                'approved_limit': row['approved_limit'],
                'current_debt': row['current_debt'],
                'age': 30  # Hardcoding Age, you can update as needed
            }
        )

    for _, row in loan_df.iterrows():
        Loan.objects.update_or_create(
            loan_id=row['loan id'],
            defaults={
                'customer_id': row['customer id'],
                'loan_amount': row['loan amount'],
                'tenure': row['tenure'],
                'interest_rate': row['interest rate'],
                'monthly_installment': row['monthly repayment (emi)'],
                'emis_paid_on_time': row['EMIs paid on time'],
                'start_date': row['start date'],
                'end_date': row['end date'],
                'repayments_left': row['tenure'] - row['EMIs paid on time']
            }
        )
