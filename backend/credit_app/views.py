from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Customer, Loan
from .serializers import CustomerSerializer
import math
from datetime import datetime, timedelta


class RegisterCustomer(APIView):
    def post(self, request):
        data = request.data
        approved_limit = round(36 * data['monthly_income'] / 100000) * 100000
        customer = Customer.objects.create(
            first_name=data['first_name'],
            last_name=data['last_name'],
            age=data['age'],
            monthly_salary=data['monthly_income'],
            approved_limit=approved_limit,
            phone_number=data['phone_number'],
            current_debt=0
        )
        serializer = CustomerSerializer(customer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
class CheckEligibility(APIView):
    def post(self, request):
        data = request.data
        try:
            customer = Customer.objects.get(customer_id=data['customer_id'])
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)

        loan_amount = data['loan_amount']
        interest_rate = data['interest_rate']
        tenure = data['tenure']

        # Credit Score Calculation Components
        loans = Loan.objects.filter(customer=customer)
        total_loans = loans.count()
        on_time_payments = sum(loan.emis_paid_on_time for loan in loans)
        loans_current_year = loans.filter(start_date__year=datetime.now().year).count()
        approved_volume = sum(loan.loan_amount for loan in loans)
        current_debt = customer.current_debt

        # Rule: If debt exceeds approved limit => score = 0
        if current_debt > customer.approved_limit:
            credit_score = 0
        else:
            # Simple heuristic model
            credit_score = 100
            credit_score -= total_loans * 5
            credit_score -= loans_current_year * 10
            credit_score += on_time_payments * 2
            credit_score = max(0, min(credit_score, 100))

        # Loan Approval Decision
        approval = False
        corrected_interest_rate = interest_rate

        if credit_score > 50:
            approval = True
        elif 30 < credit_score <= 50:
            if interest_rate < 12:
                corrected_interest_rate = 12
            approval = True
        elif 10 < credit_score <= 30:
            if interest_rate < 16:
                corrected_interest_rate = 16
            approval = True
        else:
            approval = False

        # EMI Calculation (Compound Interest)
        rate = corrected_interest_rate / 1200  # Monthly rate
        emi = loan_amount * rate * ((1 + rate) ** tenure) / (((1 + rate) ** tenure) - 1)

        # Rule: If sum of EMIs exceeds 50% of salary => reject
        existing_emis = loans.aggregate(total=models.Sum('monthly_installment'))['total'] or 0
        if (existing_emis + emi) > (0.5 * customer.monthly_salary):
            approval = False

        response = {
            'customer_id': customer.customer_id,
            'approval': approval,
            'interest_rate': interest_rate,
            'corrected_interest_rate': corrected_interest_rate,
            'tenure': tenure,
            'monthly_installment': round(emi, 2)
        }

        return Response(response, status=status.HTTP_200_OK)

class CreateLoan(APIView):
    def post(self, request):
        data = request.data
        try:
            customer =Customer.objects.get(customer_id=data['customer_id'])
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)

        # Simulate /check-eligibility inside
        eligibility_check = CheckEligibility()
        eligibility_response = eligibility_check.post(request)
        eligibility_data = eligibility_response.data

        if not eligibility_data['approval']:
            return Response({
                'loan_id': None,
                'customer_id': customer.customer_id,
                'loan_approved': False,
                'message': 'Loan not approved due to eligibility criteria.',
                'monthly_installment': eligibility_data['monthly_installment']
            })

        # Loan Approval - Create Loan Record
        loan = Loan.objects.create(
            customer=customer,
            loan_amount=data['loan_amount'],
            tenure=data['tenure'],
            interest_rate=eligibility_data['corrected_interest_rate'],
            monthly_installment=eligibility_data['monthly_installment'],
            emis_paid_on_time=0,
            start_date=datetime.now(),
            end_date=datetime.now() + timedelta(days=data['tenure'] * 30),
            repayments_left=data['tenure']
        )

        # Update Customer's Current Debt
        customer.current_debt += data['loan_amount']
        customer.save()

        return Response({
            'loan_id': loan.loan_id,
            'customer_id': customer.customer_id,
            'loan_approved': True,
            'message': 'Loan approved successfully.',
            'monthly_installment': loan.monthly_installment
        }, status=status.HTTP_201_CREATED)

class ViewLoan(APIView):
    def get(self, request, loan_id):
        try:
            loan = Loan.objects.get(loan_id=loan_id)
        except Loan.DoesNotExist:
            return Response({'error': 'Loan not found'}, status=status.HTTP_404_NOT_FOUND)

        customer = loan.customer

        response = {
            'loan_id': loan.loan_id,
            'customer': {
                'id': customer.customer_id,
                'first_name': customer.first_name,
                'last_name': customer.last_name,
                'phone_number': customer.phone_number,
                'age': customer.age
            },
            'loan_amount': loan.loan_amount,
            'interest_rate': loan.interest_rate,
            'monthly_installment': loan.monthly_installment,
            'tenure': loan.tenure
        }

        return Response(response, status=status.HTTP_200_OK)
class ViewCustomerLoans(APIView):
    def get(self, request, customer_id):
        loans = Loan.objects.filter(customer_id=customer_id)
        if not loans.exists():
            return Response({'message': 'No loans found for this customer'}, status=status.HTTP_404_NOT_FOUND)

        loan_list = []
        for loan in loans:
            loan_list.append({
                'loan_id': loan.loan_id,
                'loan_amount': loan.loan_amount,
                'interest_rate': loan.interest_rate,
                'monthly_installment': loan.monthly_installment,
                'repayments_left': loan.repayments_left
            })

        return Response(loan_list, status=status.HTTP_200_OK)
