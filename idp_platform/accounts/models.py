from django.db import models
from django.contrib.auth.models import User 

class RefugeeProfile(models.Model):
   
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    STATUS_CHOICES = [
        ('pending', 'En attente de vérification'),
        ('approved', 'Dossier Validé'),
        ('rejected', 'Dossier Refusé'),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    
   
    full_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    date_of_birth = models.DateField()
    request_letter = models.TextField()
    
    
    identity_photo = models.ImageField(upload_to='refugees/photos/')
    death_proof = models.FileField(upload_to='refugees/documents/', blank=True, null=True)
    nationality_card = models.FileField(upload_to='refugees/documents/', blank=True, null=True)
    current_address_proof = models.FileField(upload_to='refugees/documents/')
    old_address_proof = models.FileField(upload_to='refugees/documents/')
    birth_certificate = models.FileField(upload_to='refugees/documents/')
    family_authorization = models.FileField(upload_to='refugees/documents/')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} ({self.user.username})"
    



class Shelter(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    city = models.CharField(max_length=100)
    quarter = models.CharField(max_length=100, verbose_name="Quartier")
    address = models.CharField(max_length=255)
    capacity = models.IntegerField()
    description = models.TextField()
    
    # Équipements
    has_wifi = models.BooleanField(default=False)
    has_water = models.BooleanField(default=True)
    has_electricity = models.BooleanField(default=True)
    
    phone_contact = models.CharField(max_length=20)
    image = models.ImageField(upload_to='shelters/', default='default_house.jpg')
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Maison à {self.city} ({self.quarter})"

class ShelterRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('accepted', 'Acceptée'),
        ('declined', 'Refusée'),
    ]

    refugee = models.ForeignKey(RefugeeProfile, on_delete=models.CASCADE, related_name='my_requests')
   
    shelter = models.ForeignKey(Shelter, on_delete=models.CASCADE, related_name='received_requests')
    message = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Demande de {self.refugee.full_name} pour {self.shelter.city}"