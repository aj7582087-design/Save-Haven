from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from .models import RefugeeProfile, Shelter, ShelterRequest
from .forms import HostApplicationForm



def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe invalide.")
    return render(request, 'accounts/login.html')

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        if password1 != password2:
            messages.error(request, "Les mots de passe ne correspondent pas.")
            return render(request, 'accounts/register.html')
        if User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur est déjà pris.")
            return render(request, 'accounts/register.html')
        User.objects.create_user(username=username, email=email, password=password1)
        return redirect('login')
    return render(request, 'accounts/register.html')

def logout_view(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('login')



@login_required
def home(request):
    user = request.user
    refugee_profile = RefugeeProfile.objects.filter(user=user).first()
   
    shelter = Shelter.objects.filter(owner=user).first()
    
    received_requests = None
    my_requests = None

   
    if shelter:
        received_requests = ShelterRequest.objects.filter(shelter=shelter).order_by('-created_at')
    
   
    if refugee_profile:
        my_requests = ShelterRequest.objects.filter(refugee=refugee_profile).order_by('-created_at')

    context = {
        'refugee_profile': refugee_profile,
        'shelter': shelter, 
        'received_requests': received_requests,
        'my_requests': my_requests,
    }
    return render(request, 'accounts/home.html', context)



@login_required
def refugee_form(request):
    if request.method == 'POST':
        
        dob = request.POST.get('date_of_birth')
        
       
        if not dob:
            messages.error(request, "La date de naissance est obligatoire.")
            return render(request, 'accounts/refugee_form.html')

        RefugeeProfile.objects.create(
            user=request.user,
            full_name=request.POST.get('full_name'),
            phone=request.POST.get('phone'),
            date_of_birth=dob, 
            request_letter=request.POST.get('request_letter'),
           
            identity_photo=request.FILES.get('identity_photo'),
            current_address_proof=request.FILES.get('current_address_proof'),
            old_address_proof=request.FILES.get('old_address_proof'),
            birth_certificate=request.FILES.get('birth_certificate'),
            family_authorization=request.FILES.get('family_authorization'),
        )
        return redirect('home')
    return render(request, 'accounts/refugee_form.html')

@login_required
def find_shelter(request):
    refugee = RefugeeProfile.objects.filter(user=request.user).first()
    
    if not refugee:
        messages.error(request, "Veuillez remplir votre profil réfugié.")
        return redirect('home')

    query = request.GET.get('city', '').strip()
    shelters = [] 

    if query:
        # On ne cherche que si l'utilisateur a tapé quelque chose
        shelters = Shelter.objects.filter(city__icontains=query, is_available=True)
    
    return render(request, 'accounts/shelter_list.html', {
        'shelters': shelters,
        'city_query': query
    })



@login_required
def host_apply(request):
   
    instance = Shelter.objects.filter(owner=request.user).first()
    
    if request.method == 'POST':
        form = HostApplicationForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            shelter = form.save(commit=False)
            shelter.owner = request.user  
            shelter.save()
            messages.success(request, "Vos informations d'hébergement ont été mises à jour.")
            return redirect('home')
    else:
        form = HostApplicationForm(instance=instance)
        
    return render(request, 'accounts/host_form.html', {'form': form})
@login_required
def send_request(request, shelter_id):
    
    shelter = get_object_or_404(Shelter, id=shelter_id)
    refugee = RefugeeProfile.objects.filter(user=request.user).first()
    
    if not refugee:
        messages.error(request, "Vous devez avoir un profil de réfugié pour postuler.")
        return redirect('home')

    
    req, created = ShelterRequest.objects.get_or_create(
        refugee=refugee, 
        shelter=shelter,
        defaults={'status': 'pending'}
    )

    if not created:
        messages.warning(request, "Vous avez déjà envoyé une demande pour ce logement.")
        return redirect('find_shelter')

    # 3. Préparation de l'email pour l'hôte (le propriétaire du shelter)
    domain = request.build_absolute_uri('/')[:-1]
    url_accepter = domain + reverse('manage_request', args=[req.id, 'accepted'])
    url_refuser = domain + reverse('manage_request', args=[req.id, 'declined'])

    subject = f"🏠 Nouvelle demande : {refugee.full_name} cherche un refuge"
    message_text = f"""
    Bonjour {shelter.owner.username},

    Le réfugié {refugee.full_name} a vu votre annonce pour le logement à {shelter.city} ({shelter.quarter}) et souhaite postuler.

    Informations du réfugié :
    - Nom : {refugee.full_name}
    - Téléphone : {refugee.phone}

    Vous pouvez répondre à cette demande en cliquant sur l'un des liens ci-dessous :
    ✅ ACCEPTER : {url_accepter}
    ❌ REFUSER : {url_refuser}

    Cordialement,
    L'équipe Safe-Haven.
    """

    try:
        send_mail(
            subject,
            message_text,
            settings.DEFAULT_FROM_EMAIL,
            [shelter.owner.email], 
            fail_silently=False,
        )
        messages.success(request, "Votre demande a été envoyée ! L'hôte a reçu un email de notification.")
    except Exception as e:
        print(f"Erreur email: {e}")
        messages.warning(request, "Demande enregistrée, mais l'hôte n'a pas pu être notifié par email.")

    return redirect('home')



@login_required
def manage_request(request, request_id, new_status):
    shelter_request = get_object_or_404(ShelterRequest, id=request_id)
    
   
    if shelter_request.shelter.owner != request.user:
        messages.error(request, "Vous n'avez pas l'autorisation de gérer cette demande.")
        return redirect('home')

    shelter_request.status = new_status
    shelter_request.save()
    
  
    if new_status == 'accepted':
        # shelter_request.shelter.is_available = False
        # shelter_request.shelter.save()
        pass

    return render(request, 'accounts/manage_confirmation.html', {
        'status': new_status,
        'request': shelter_request
    })