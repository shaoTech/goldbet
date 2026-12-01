
from django.contrib import admin
from .models import FootballMatch, BettingMarket, MarketSelection


class MarketSelectionInline(admin.TabularInline):
    model = MarketSelection
    extra = 1


@admin.register(FootballMatch)
class FootballMatchAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'league',
        'home_team',
        'away_team',
        'kickoff',
        'status',
        'is_published',
    )
    list_filter = ('status', 'is_published', 'league')
    search_fields = ('home_team', 'away_team', 'league')


@admin.register(BettingMarket)
class BettingMarketAdmin(admin.ModelAdmin):
    list_display = ('name', 'match', 'market_type', 'is_active')
    list_filter = ('market_type', 'is_active')
    search_fields = ('name', 'match__home_team', 'match__away_team')
    inlines = [MarketSelectionInline]


@admin.register(MarketSelection)
class MarketSelectionAdmin(admin.ModelAdmin):
    list_display = ('name', 'market', 'odds', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'market__name')
