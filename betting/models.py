
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class FootballMatch(models.Model):

    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('live', 'Live'),
        ('finished', 'Finished'),
    ]

    # Match information
    league = models.CharField(max_length=150)

    home_team = models.CharField(max_length=100)
    away_team = models.CharField(max_length=100)

    kickoff = models.DateTimeField()

    # Match status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='upcoming'
    )

    # Match score
    home_score = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    away_score = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    # 1X2 betting odds
    home_win_odds = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[
            MinValueValidator(1.01),
            MaxValueValidator(1000)
        ]
    )

    draw_odds = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[
            MinValueValidator(1.01),
            MaxValueValidator(1000)
        ]
    )

    away_win_odds = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[
            MinValueValidator(1.01),
            MaxValueValidator(1000)
        ]
    )

    # Publishing control
    is_published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['kickoff']

    def __str__(self):
        return f"{self.home_team} vs {self.away_team}"


class BettingMarket(models.Model):

    MARKET_TYPES = [
        ('over_under', 'Over / Under Goals'),
        ('btts', 'Both Teams to Score'),
        ('double_chance', 'Double Chance'),
        ('correct_score', 'Correct Score'),
        ('half_full_time', 'Half-Time / Full-Time'),
        ('other', 'Other Market'),
    ]

    match = models.ForeignKey(
        FootballMatch,
        on_delete=models.CASCADE,
        related_name='markets'
    )

    name = models.CharField(max_length=150)

    market_type = models.CharField(
        max_length=30,
        choices=MARKET_TYPES,
        default='other'
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                fields=['match', 'name'],
                name='unique_market_name_per_match'
            )
        ]

    def __str__(self):
        return f"{self.match} - {self.name}"


class MarketSelection(models.Model):

    market = models.ForeignKey(
        BettingMarket,
        on_delete=models.CASCADE,
        related_name='selections'
    )

    name = models.CharField(max_length=100)

    odds = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        validators=[
            MinValueValidator(1.01),
            MaxValueValidator(1000)
        ]
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']
        constraints = [
            models.UniqueConstraint(
                fields=['market', 'name'],
                name='unique_selection_per_market'
            )
        ]

    def __str__(self):
        return f"{self.market.name} - {self.name}"
