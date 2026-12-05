from django.urls import path
from .views import *

urlpatterns = [
    path('dashboard/',dashboard,name='dashboard'),
    path('',login_view,name='login'),
    path('logout/',logout_view,name='logout'),
    path('claim_submit/',claim_submit,name='claim_submit'),
    path('expense_claim/',expense_claim,name='expense_claim'),
    path('my_claims/',my_claims,name='my_claims'),
    path('manager_pending/',manager_pending,name='manager_pending'),
    path('finance_pending/',finance_pending,name='finance_pending'),
    path('manager_approval/<int:pk>/',manager_approval,name='manager_approval'),
    path('manager_rejection/<int:pk>/',manager_reject,name='manager_rejection'),
    path('finance_approval/<int:pk>/',finance_approval,name='finance_approval'),
    path('finance_rejection/<int:pk>/',finance_rejection,name='finance_rejection'),
    path('rejected_claims/',rejected_claims,name='rejected_claims'),
    path('approved_claims/',approved_claims,name='approved_claims'),
    path('draft_action/<int:id>/',draft_action,name='draft_action'),
]