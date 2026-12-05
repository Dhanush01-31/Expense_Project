from .models import *
from django.db.models import Q

def count_of_manager(request):
    if request.user.is_authenticated:
        user = request.user.id        
        manage_pending = claims.objects.filter(Q(status='PENDING') | Q(status='MANAGER_PENDING'))

        return {'manage_pending':manage_pending}

    return {'manage_pending':0}

def pending_request(request):
    if request.user.is_authenticated:
        pending_count = claims.objects.filter(Q(status='PENDING') | Q(status='MANAGER_PENDING') | Q(status='FINANCE_PENDING')).count()

        return {'pending_count':pending_count}
    return {'pending_count':0}


def group_finder(request):
    if not request.user.is_authenticated:
        return {'group_name':None}

    user =request.user

    try:
        group_name = str(Group.objects.get(user=user))
    except Group.DoesNotExist:
        group_name = None

    return {'group_name':group_name}

def total_claims(request):
    if not request.user.is_authenticated:
        return {'total_count':0}

    total_count = claims.objects.all().count()

    return {'total_count':total_count}


def approved_count(request):
    if not request.user.is_authenticated:
        return {'approve_count':0}

    approve_count = claims.objects.filter(status='APPROVED').count()

    return {'approve_count':approve_count}

def rejected_count(request):
    if not request.user.is_authenticated:
        return {'reject_count':0}

    reject_count = claims.objects.filter(status='REJECTED').count()

    return {'reject_count':reject_count}


