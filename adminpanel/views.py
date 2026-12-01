
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.db import transaction
from django.utils import timezone
from betting.models import FootballMatch
from betting.models import FootballMatch, BettingMarket, MarketSelection
from decimal import Decimal, InvalidOperation

from accounts.models import User
from wallet.models import WalletRequest


@staff_member_required(login_url='login')
def admin_dashboard(request):

    total_users = User.objects.count()

    total_deposits = WalletRequest.objects.filter(
        request_type='deposit'
    ).count()

    pending_deposits = WalletRequest.objects.filter(
        request_type='deposit',
        status='pending'
    ).count()

    approved_deposits = WalletRequest.objects.filter(
        request_type='deposit',
        status='approved'
    ).count()

    recent_requests = WalletRequest.objects.select_related(
        'user'
    ).order_by('-created_at')[:10]

    context = {
        'total_users': total_users,
        'total_deposits': total_deposits,
        'pending_deposits': pending_deposits,
        'approved_deposits': approved_deposits,
        'recent_requests': recent_requests,
    }

    return render(request, 'adminpanel/dashboard.html', context)


# WALLET MANAGEMENT

@staff_member_required(login_url='login')
def admin_wallet_requests(request):

    requests = WalletRequest.objects.select_related(
        'user'
    ).order_by('-created_at')

    pending_count = requests.filter(status='pending').count()
    approved_count = requests.filter(status='approved').count()

    return render(request, 'adminpanel/wallet_requests.html', {
        'wallet_requests': requests,
        'pending_count': pending_count,
        'approved_count': approved_count,
    })



# APPROVE OR REJECT WALLET REQUESTS
@staff_member_required(login_url='login')
@require_POST
def review_wallet_request(request, request_id):

    action = request.POST.get('action')

    if action not in ['approve', 'reject']:
        messages.error(request, 'Invalid review action.')
        return redirect('admin_wallet_requests')

    with transaction.atomic():

        wallet_request = get_object_or_404(
            WalletRequest.objects.select_for_update(),
            id=request_id
        )

        if wallet_request.status != 'pending':
            messages.warning(
                request,
                'This request has already been reviewed.'
            )
            return redirect('admin_wallet_requests')

        if action == 'approve':

            # Only deposit requests can be approved here.
            if wallet_request.request_type != 'deposit':
                messages.error(
                    request,
                    'Withdrawal approval is not enabled yet.'
                )
                return redirect('admin_wallet_requests')

            user = User.objects.select_for_update().get(
                id=wallet_request.user_id
            )

            # Credit the balance exactly once.
            user.balance = user.balance + wallet_request.amount
            user.save(update_fields=['balance'])

            wallet_request.status = 'approved'

        else:
            wallet_request.status = 'rejected'

        wallet_request.reviewed_by = request.user
        wallet_request.reviewed_at = timezone.now()
        wallet_request.save(update_fields=[
            'status',
            'reviewed_by',
            'reviewed_at',
        ])

    if action == 'approve':
        messages.success(
            request,
            'Deposit approved and user wallet credited successfully.'
        )
    else:
        messages.success(
            request,
            'Wallet request rejected successfully.'
        )

    return redirect('admin_wallet_requests')

# USER MANAGEMENT
@staff_member_required(login_url='login')
def admin_users(request):
    search_query = request.GET.get('q', '').strip()

    users = User.objects.filter(
        is_superuser=False,
        is_staff=False
    ).order_by('-date_joined')

    if search_query:
        users = users.filter(phone__icontains=search_query)

    context = {
        'users': users,
        'search_query': search_query,
        'total_users': User.objects.filter(
            is_superuser=False,
            is_staff=False
        ).count(),
        'active_users': User.objects.filter(
            is_superuser=False,
            is_staff=False,
            is_suspended=False
        ).count(),
        'suspended_users': User.objects.filter(
            is_superuser=False,
            is_staff=False,
            is_suspended=True
        ).count(),
    }

    return render(request, 'adminpanel/user.html', context)


# SUSPEND OR REACTIVATE USER
@staff_member_required(login_url='login')
@require_POST
def toggle_user_status(request, user_id):
    user = get_object_or_404(
        User,
        id=user_id,
        is_superuser=False,
        is_staff=False
    )

    user.is_suspended = not user.is_suspended
    user.save(update_fields=['is_suspended'])

    if user.is_suspended:
        messages.success(request, 'User account suspended successfully.')
    else:
        messages.success(request, 'User account reactivated successfully.')

    return redirect('admin_users')


# FOOTBALL MATCH MANAGEMENT


# FOOTBALL MATCH MANAGEMENT

@staff_member_required(login_url='login')
def admin_matches(request):

    if request.method == 'POST':
        league = request.POST.get('league', '').strip()
        home_team = request.POST.get('home_team', '').strip()
        away_team = request.POST.get('away_team', '').strip()
        kickoff = request.POST.get('kickoff', '').strip()

        home_odds = request.POST.get('home_win_odds', '').strip()
        draw_odds = request.POST.get('draw_odds', '').strip()
        away_odds = request.POST.get('away_win_odds', '').strip()

        from decimal import Decimal, InvalidOperation

        try:
            if not all([
                league, home_team, away_team, kickoff,
                home_odds, draw_odds, away_odds
            ]):
                raise ValueError('All fields are required.')

            if home_team.casefold() == away_team.casefold():
                raise ValueError('Home and away teams must be different.')

            kickoff_date = timezone.datetime.fromisoformat(kickoff)
            if timezone.is_naive(kickoff_date):
                kickoff_date = timezone.make_aware(kickoff_date)

            odds = [
                Decimal(home_odds),
                Decimal(draw_odds),
                Decimal(away_odds)
            ]

            if any(
                not odd.is_finite() or odd < Decimal('1.01')
                or odd > Decimal('1000')
                for odd in odds
            ):
                raise ValueError('Each odd must be between 1.01 and 1000.')

            FootballMatch.objects.create(
                league=league,
                home_team=home_team,
                away_team=away_team,
                kickoff=kickoff_date,
                home_win_odds=odds[0],
                draw_odds=odds[1],
                away_win_odds=odds[2],
                status='upcoming',
                is_published=False
            )

            messages.success(request, 'Football match added successfully.')
            return redirect('admin_matches')

        except (ValueError, InvalidOperation, TypeError, OverflowError) as error:
            messages.error(request, str(error) or 'Please enter valid match details.')

    matches = FootballMatch.objects.all().order_by('-kickoff')

    context = {
        'matches': matches,
        'total_matches': matches.count(),
        'upcoming_matches': matches.filter(status='upcoming').count(),
        'live_matches': matches.filter(status='live').count(),
        'published_matches': matches.filter(is_published=True).count(),
    }

    return render(request, 'adminpanel/matches.html', context)



@staff_member_required(login_url='login')
@require_POST
def toggle_match_published(request, match_id):
    match = get_object_or_404(FootballMatch, id=match_id)

    match.is_published = not match.is_published
    match.save(update_fields=['is_published'])

    if match.is_published:
        messages.success(request, 'Match published successfully.')
    else:
        messages.success(request, 'Match unpublished successfully.')

    return redirect('admin_matches')


# BETTING MARKET MANAGEMENT

@staff_member_required(login_url='login')
def admin_market_management(request, match_id):

    match = get_object_or_404(FootballMatch, id=match_id)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_market':
            name = request.POST.get('name', '').strip()
            market_type = request.POST.get('market_type', 'other')

            valid_types = dict(BettingMarket.MARKET_TYPES)

            if not name or market_type not in valid_types:
                messages.error(request, 'Enter a valid market name and type.')
            else:
                try:
                    market, created = BettingMarket.objects.get_or_create(
                        match=match,
                        name=name,
                        defaults={'market_type': market_type}
                    )

                    if created:
                        messages.success(request, 'Betting market added successfully.')
                    else:
                        messages.warning(request, 'This market already exists for this match.')

                except Exception:
                    messages.error(request, 'Could not create the betting market.')

            return redirect('admin_market_management', match_id=match.id)

        elif action == 'add_selection':
            market_id = request.POST.get('market_id')
            selection_name = request.POST.get('selection_name', '').strip()
            odds_value = request.POST.get('odds', '').strip()

            market = get_object_or_404(
                BettingMarket,
                id=market_id,
                match=match
            )

            try:
                odds = Decimal(odds_value)

                if (
                    not selection_name
                    or not odds.is_finite()
                    or odds < Decimal('1.01')
                    or odds > Decimal('1000')
                ):
                    raise ValueError

                selection, created = MarketSelection.objects.get_or_create(
                    market=market,
                    name=selection_name,
                    defaults={'odds': odds}
                )

                if created:
                    messages.success(request, 'Selection and odds added successfully.')
                else:
                    messages.warning(request, 'This selection already exists in this market.')

            except (InvalidOperation, ValueError, TypeError):
                messages.error(request, 'Enter a valid selection name and odds between 1.01 and 1000.')

            return redirect('admin_market_management', match_id=match.id)

        elif action == 'toggle_market':
            market = get_object_or_404(
                BettingMarket,
                id=request.POST.get('market_id'),
                match=match
            )

            market.is_active = not market.is_active
            market.save(update_fields=['is_active'])
            messages.success(request, 'Market status updated.')

            return redirect('admin_market_management', match_id=match.id)

        elif action == 'toggle_selection':
            selection = get_object_or_404(
                MarketSelection,
                id=request.POST.get('selection_id'),
                market__match=match
            )

            selection.is_active = not selection.is_active
            selection.save(update_fields=['is_active'])
            messages.success(request, 'Selection status updated.')

            return redirect('admin_market_management', match_id=match.id)

        elif action == 'update_odds':
            selection = get_object_or_404(
                MarketSelection,
                id=request.POST.get('selection_id'),
                market__match=match
            )

            try:
                odds = Decimal(request.POST.get('odds', '').strip())

                if not odds.is_finite() or odds < Decimal('1.01') or odds > Decimal('1000'):
                    raise ValueError

                selection.odds = odds
                selection.save(update_fields=['odds'])
                messages.success(request, 'Odds updated successfully.')

            except (InvalidOperation, ValueError, TypeError):
                messages.error(request, 'Enter valid odds between 1.01 and 1000.')

            return redirect('admin_market_management', match_id=match.id)

        else:
            messages.error(request, 'Invalid action.')
            return redirect('admin_market_management', match_id=match.id)

    markets = BettingMarket.objects.filter(
        match=match
    ).prefetch_related('selections')

    return render(request, 'adminpanel/market_management.html', {
        'match': match,
        'markets': markets,
    })

