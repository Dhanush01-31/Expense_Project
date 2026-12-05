from django.shortcuts import render,redirect
from django.contrib import messages
from django.contrib.auth.models import User,Group
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.contrib.auth import login,logout,authenticate
from django.contrib.auth.decorators import login_required
# models
from .models import *
from django.db import transaction


# Dashboard view.
@login_required(login_url='login')
def dashboard(request):
    return render(request, 'dashboard.html')

# Login view
def login_view(request):
    if request.method == "POST":
        username = str(request.POST.get('username','')).strip()
        password = str(request.POST.get('password','')).strip()


        if not username:
            messages.error(request, 'Username is required')
            return redirect('login')

        if not password:
            messages.error(request, 'Password is required')

        if '@' in username:
            try : 
                user_obj = User.objects.get(email__iexact=username.lower())
                username = user_obj.username
            except User.DoesNotExist:
                messages.error(request, 'User does not have an account')
                return redirect('login')
        else:
            username = username


        user = authenticate(request, username=username,password=password)

        if user is not None:
            login(request,user)
            messages.success(request, 'Login successfull')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')
            return redirect('login')

    return render(request,'login.html')


@login_required(login_url='login')
def logout_view(request):
    logout(request)
    messages.success(request,'Logout successfull')
    return redirect('login')

@login_required(login_url='login')
def claim_submit(request):
    claim_types = claims.CLAIM_TYPES
    return render(request, 'claim_submit.html',{'claim_types':claim_types})


@login_required(login_url='dashboard')
def expense_claim(request):
    user = request.user

    if not request.user.is_authenticated:
        messages.error(request, "You can't have an access to submit claims")
        return redirect('claim_submit')

    if request.method == 'POST':
        claim_title = str(request.POST.get('claim_title','')).strip()
        amount = request.POST.get('amount')
        claim_type = str(request.POST.get('claim_types','')).strip()
        description = str(request.POST.get('description','')).strip()

        if not claim_title:
            messages.error(request,'Claim title is required to submit a claim')
            return redirect('claim_submit')

        if not amount:
            messages.error(request, 'claim amount is required to submit a claim')
            return redirect('claim_submit')

        if not claim_type:
            messages.error(request, 'Claim types is required to submit a claim')
            return redirect('claim_submit')

        if not description:
            messages.error(request,'Claim types is required to submit a claim')
            return redirect('claim_submit')

        try:
            exp_amount = float(amount)
        except ValueError:
            messages.error(request, 'Invalid amount type. Please check your claim amount field')
            return redirect('claim_submit')

        if exp_amount <= 0 :
            messages.error(request, "Claim amount should be not a negative integer or 0")
            return redirect('claim_submit')

        status = claims.STATUS[1][0]

        claim = claims.objects.create(claim_title=claim_title,amount=amount,claim_type=claim_type,description=description,status=status,user=user)


        messages.success(request,'Your claims submitted sucessfully')

        return redirect('claim_submit')

    return redirect('claim_submit')      


@login_required(login_url='dashboard')
def my_claims(request):
    if not request.user.is_authenticated:
        return redirect('my_claims')
    
    expense_claims = claims.objects.filter(user=request.user.id)
    return render(request, 'my_claims.html',{'expense_claims':expense_claims})


@login_required(login_url='dashboard')
def manager_pending(request):
    if not request.user.is_authenticated:
        return redirect('dashboard')
    user = request.user
    print("User : ",user)
    try:
        group_name = Group.objects.get(user=user)
    except Group.DoesNotExist:
        print("The user does not belong to any group")
    print('Group_name : ',group_name)
    pending_claims = claims.objects.filter(status='MANAGER_PENDING')    
    return render(request,'manager_pending.html',{'pending_claims':pending_claims})

@login_required(login_url='dashboard')
def finance_pending(request):
    if not request.user.is_authenticated:
        return redirect('dashboard')

    finance_pendings = claims.objects.filter(status='FINANCE_PENDING')
    return render(request, 'Finance_pending.html',{'finance_pendings':finance_pendings})

@transaction.atomic
@login_required(login_url='dashboard')
def manager_approval(request,pk):
    user = request.user

    if not user.is_authenticated:
        messages.error(request,'User is not authenticated')
        return redirect('dashboard')

    if user.is_superuser:
        messages.error(request,"You don't have an access to this action")
        return redirect('manager_pending')

    try:
        group_name = str(Group.objects.get(user=user))
    except Group.DoesNotExist:
        print('User does not belong to any groups')
        messages.error(request,"You don't have an access to this action")
        return redirect('manager_pending')

    try:
        claim = claims.objects.select_for_update().get(id=pk)
    except claims.DoesNotExist:
        print('Claim does not exist')
        messages.error(request, 'CLaim is not exist')
        return redirect('manager_pending')

    print('claim : ',claim.status)
    print('group_name : ',group_name)

    if group_name == 'Manager' and  claim.status == 'MANAGER_PENDING':

       claim.status = 'FINANCE_PENDING'

       claim.manager_approved=user

       claim.save(update_fields=['status','manager_approved'])

       messages.success(request,'Claim Approved successfully')

       return redirect('manager_pending')

    messages.error(request,'Something went wrong')
    return redirect('manager_pending')

@transaction.atomic
@login_required(login_url='dashboard')
def manager_reject(request,pk):

    user = request.user

    if not user.is_authenticated:
        messages.error(request,'User is not authenticated')
        return redirect('dashboard')

    if user.is_superuser:
        messages.error(request,"You don't have an access to this action")
        return redirect('manager_pending')

    try:
        group_name = str(Group.objects.get(user=user))
    except Group.DoesNotExist:
        messages.error(request, "You don't have an access to this action")
        return redirect('manager_pending')

    try:
        claim = claims.objects.select_for_update().get(id=pk)
    except claims.DoesNotExist:
        messages.error(request, 'Claim is not exist')
        return redirect('manager_pending')

    if group_name == 'Manager' and claim.status == 'MANAGER_PENDING' and user.is_authenticated:

        claim.status = 'REJECTED'

        claim.manager_approved=user

        claim.save(updated_fields=['status','manager_approved'])

        messages.success(request, "Finance approval successfull")

        return redirect('manager_pending')

    messages.error(request,'Something went wrong')
    return redirect('manager_pending')


@transaction.atomic
@login_required(login_url='dashboard')
def finance_approval(request,pk):
    user = request.user

    if not user.is_authenticated:
        messages.error(request,'User is not authenticated')
        return redirect('dashboard')

    if user.is_superuser:
       messages.error(request,"You don't have an access to this action")
       return redirect('finance_pending')

    try:
        group_name = str(Group.objects.get(user=user))
    except Group.DoesNotExist:
        messages.error(request,"You don't have an access to this action")
        return redirect('finance_pending')

    try:
        claim = claims.objects.select_for_update().get(id=pk)
    except claims.DoesNotExist:
        messages.error(request,"Claim is not exist")
        return redirect('finance_pending')

    if group_name == 'Finance Manager' and user.is_authenticated and claim.status == 'FINANCE_PENDING':

        claim.status = 'APPROVED'

        claim.finance_approved=user

        claim.save(update_fields=['status','finance_approved'])

        messages.success(request,'CLaim approved by finanace approver')

        return redirect('finance_pending')

    if claim.status != 'FINANCE_PENDING':
        messages.error(request,'Claim is not in finance pending status')
        return redirect('finance_pending')

    messages.error(request,'Something went wrong')
    return redirect('finance_pending')

@transaction.atomic
@login_required(login_url='dashboard')
def finance_rejection(request,pk):

    user = request.user

    if not user.is_authenticated:
        messages.error(request,'User is not authenticated')
        return redirect('dashboard')

    if user.is_superuser:
       messages.error(request,"You don't have an access to this action")
       return redirect('finance_pending')

    try:
        group_name = str(Group.objects.get(user=user))
    except Group.DoesNotExist:
        messages.error(request,"You don't have an access to this action")
        return redirect('finance_pending')

    try:
        claim = claims.objects.select_for_update().get(id=pk)
    except claims.DoesNotExist:
        messages.error(request,"Claim is not exist")
        return redirect('finance_pending')

    if group_name == 'Finance Manager' and user.is_authenticated and claim.status == 'FINANCE_PENDING':

        claim.status = 'REJECTED'

        claim.finance_approved=user

        claim.save(update_fields=['status','finance_approved'])

        messages.success(request,'CLaim rejected by finanace approver')

        return redirect('finance_pending')

    if claim.status != 'FINANCE_PENDING':
        messages.error(request,'Claim is not in finance pending status')
        return redirect('finance_pending')

    messages.error(request,'Something went wrong')
    return redirect('finance_pending')


@login_required(login_url='dashboard')
def rejected_claims(request):

    user = request.user

    if not user.is_authenticated:
        return redirect('dashboard')

    try:
        group_name = Group.objects.get(user=user)
    except Group.DoesNotExist:
        messages.error(request, "You Doesn't belong to any groups")
        return redirect('rejected_claims')

    if str(group_name) == 'Finance Manager':
        reject_claims = claims.objects.filter(finance_approved=user,status='REJECTED')
    elif str(group_name) == 'Manager':
        reject_claims = claims.objects.filter(manager_approved=user,status='REJECTED')
    else:
        reject_claims = None

    return render(request, 'rejected.html',{'reject_claims':reject_claims})



@login_required(login_url='dashboard')
def approved_claims(request):

    user = request.user

    if not user.is_authenticated:
        return redirect('dashboard')

    approve_claims = claims.objects.filter(status='APPROVED')

    return render(request, 'approved_claims.html',{'approve_claims':approve_claims})


@login_required(login_url='dashboard')
def draft_action(request,id):
    user = request.user

    if user.is_authenticated and id:

        try:
            claim = claims.objects.get(id=id)
        except claims.DoesNotExist:
            messages.warning(request,'Claim Does not Exist')
            return redirect('my_claims')

        if claim.status == claims.STATUS[2][0]:
            messages.warning(request,'This claim has already published')
            return redirect('my_claims')

        claim.status=claims.STATUS[2][0]

        claim.save()

        messages.success(request,'Your claim published successfully')

    return redirect('my_claims')