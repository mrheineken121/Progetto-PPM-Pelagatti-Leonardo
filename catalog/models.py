from django.db import models

# Create your models here.

class Product(models.Model):
    SEX_CHOICES = (
        ('Uomo', 'Uomo'),
        ('Donna', 'Donna'),
        ('Bambino', 'Bambino'),
    )

    MACRO_CATEGORY_CHOICES = (
        ('Abbigliamento', 'Abbigliamento'),
        ('Scarpe', 'Scarpe'),
        ('Accessori', 'Accessori'),
        ('Altro', 'Altro'),
    )

    SUBCATEGORY_CHOICES = [
        # Abbigliamento
        ('Camicie', 'Camicie'),
        ('T-Shirt e Top', 'T-Shirt e Top'),
        ('Maglie e Felpe', 'Maglie e Felpe'),
        ('Jeans e Denim', 'Jeans e Denim'),
        ('Pantaloni', 'Pantaloni'),
        ('Giubbotti', 'Giubbotti'),
        ('Costumi e Beachwear', 'Costumi e Beachwear'),
    
        # Scarpe
        ('Sneakers', 'Sneakers'),
        ('Mocassini', 'Mocassini'),
        ('Stringate', 'Stringate'),


        # Accessori
        ('Zaini', 'Zaini'),
        ('Occhiali', 'Occhiali'),
        ('Cappelli', 'Cappelli'),
        ('Orologi', 'Orologi'),
        ('Gioielli', 'Gioielli'),
        
        # Altro
        ('Altro', 'Altro'),
    ]
    name = models.CharField(max_length=150)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField()
    category = models.CharField(max_length=50, choices=MACRO_CATEGORY_CHOICES, default='Altro')  # macro-categoria
    sub_category = models.CharField(max_length=50, choices=SUBCATEGORY_CHOICES, default='Altro')  # sub-categoria
    image = models.ImageField(upload_to='products/')
    one_size = models.BooleanField(default=False)
    sesso = models.CharField(max_length=10, choices=SEX_CHOICES, default='Uomo')
    embedding = models.JSONField(null=True, blank=True)

    def __str__(self):
        return self.name