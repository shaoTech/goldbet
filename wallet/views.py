
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from .models import WalletRequest


@login_required

@login_required
def wallet_home(request):
    if request.user.is_suspended:
        messages.error(request, 'Your account is suspended.')
        return redirect('login')

    transactions = WalletRequest.objects.filter(
        user=request.user
    )

    approved_count = transactions.filter(
        status='approved'
    ).count()

    pending_count = transactions.filter(
        status='pending'
    ).count()

    deposit_count = transactions.filter(
        request_type='deposit'
    ).count()

    return render(request, 'wallet/wallet.html', {
        'transactions': transactions,
        'approved_count': approved_count,
        'pending_count': pending_count,
        'deposit_count': deposit_count,
    })



@login_required
@require_POST
def create_wallet_request(request):
    if request.user.is_suspended:
        messages.error(request, 'Your account is suspended.')
        return redirect('login')

    request_type = request.POST.get('request_type')
    amount = request.POST.get('amount')
    payment_method = request.POST.get('payment_method', '').strip()
    reference = request.POST.get('reference', '').strip()

    if request_type not in ['deposit', 'withdrawal']:
        messages.error(request, 'Invalid transaction type.')
        return redirect('wallet')

    try:
        from decimal import Decimal, InvalidOperation

        amount = Decimal(amount)

        if not amount.is_finite() or amount < Decimal('1') or amount > Decimal('9999999999.99'):
            raise ValueError

    except (InvalidOperation, ValueError, TypeError):
        messages.error(request, 'Enter a valid amount of at least TSh 1.')
        return redirect('wallet')

    if request_type == 'withdrawal':
        messages.error(
            request,
            'Withdrawal requests will be enabled after the wallet approval system is configured.'
        )
        return redirect('wallet')

    WalletRequest.objects.create(
        user=request.user,
        request_type=request_type,
        amount=amount,
        payment_method=payment_method,
        reference=reference,
    )

    messages.success(
        request,
        'Your deposit request has been submitted for admin review.'
    )

    return redirect('wallet')
