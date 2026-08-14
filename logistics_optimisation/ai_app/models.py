from django.db import models

class LogisticsData(models.Model):
    product_type = models.CharField(max_length=50)
    order_qty = models.IntegerField()
    stock = models.IntegerField()
    revenue = models.FloatField()
    mfg_cost = models.FloatField()
    ship_cost = models.FloatField()
    # Add more fields as per your cleaned CSV (e.g. carrier, transport_mode, etc.)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']