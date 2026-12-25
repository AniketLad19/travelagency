from django.db import models

class TourPackage(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    duration_nights = models.PositiveIntegerField()
    duration_days = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    short_description = models.CharField(
        max_length=180, blank=True,
        help_text="One-line teaser shown on homepage/listing cards (not the full itinerary)."
    )

    itinerary = models.TextField()
    inclusions = models.TextField()
    exclusions = models.TextField()

    poster_image = models.ImageField(upload_to='packages/posters/', blank=True, null=True)
    hero_image_url = models.URLField(max_length=500, blank=True)
    alt_text = models.CharField(max_length=150, blank=True)

    def __str__(self):
        return self.title

    @property
    def display_image(self):
        if self.poster_image:
            return self.poster_image.url
        return self.hero_image_url

    @property
    def starting_price(self):
        cheapest = self.pricing_rows.order_by('price_per_person').first()
        return cheapest.price_per_person if cheapest else None


class PackageFAQ(models.Model):
    package = models.ForeignKey(TourPackage, on_delete=models.CASCADE, related_name='faqs')
    question = models.CharField(max_length=255)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.question

class PackagePricing(models.Model):
    TRAVEL_MODE_CHOICES = [
        ('train', 'Full Train'),
        ('bus', 'Full Bus'),
        ('combo', 'Combo (Bus + Train)'),
    ]
    package = models.ForeignKey(TourPackage, on_delete=models.CASCADE, related_name='pricing_rows')
    travel_mode = models.CharField(max_length=10, choices=TRAVEL_MODE_CHOICES)
    pax_count = models.PositiveIntegerField()  # 1 to 10
    price_per_person = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ('package', 'travel_mode', 'pax_count')
        ordering = ['travel_mode', 'pax_count']

    def __str__(self):
        return f"{self.package.title} - {self.get_travel_mode_display()} - {self.pax_count} pax"

class PackageImage(models.Model):
    package = models.ForeignKey(TourPackage, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to='packages/gallery/')
    caption = models.CharField(max_length=150, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.package.title} - image {self.id}"

from django.conf import settings

class Enquiry(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('contacted', 'Contacted'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]
    OCCUPANCY_CHOICES = [
        ('solo', 'Solo'),
        ('couple', 'Couple'),
        ('group', 'Group'),
    ]
    CATEGORY_CHOICES = [
        ('budget', 'Budget'),
        ('standard', 'Standard'),
        ('luxury', 'Luxury'),
    ]
    PAYMENT_STATUS_CHOICES = [
    ('unpaid', 'Unpaid'),
    ('paid', 'Paid'),
    ('failed', 'Failed'),
    ]


    occupancy_type = models.CharField(max_length=20, choices=OCCUPANCY_CHOICES, blank=True)
    group_size = models.PositiveIntegerField(null=True, blank=True)
    hotel_category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, blank=True)

    package = models.ForeignKey(TourPackage, on_delete=models.CASCADE, related_name='enquiries')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='enquiries')

    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    travel_date = models.DateField()
    adults = models.PositiveIntegerField(default=1)
    children = models.PositiveIntegerField(default=0)
    city = models.CharField(max_length=100, blank=True)
    special_request = models.TextField(blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_enquiries')
    internal_notes = models.TextField(blank=True)

    travel_mode = models.CharField(max_length=10, choices=PackagePricing.TRAVEL_MODE_CHOICES, blank=True)
    price_per_person = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS_CHOICES, default='unpaid')
    phonepe_txn_id = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} - {self.package.title}"

