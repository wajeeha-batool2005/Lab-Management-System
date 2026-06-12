from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.timezone import now
from .models import Lab
from accounts.models import CustomUser
import json
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from resources.models import Resource
from staff.models import Staff

# For dashboard "Go to Labs" link
def labs_page(request):
    return render(request, 'labs.html')  # This will load your labs.html template


# --------------------------------------
# Helper function
# --------------------------------------
def is_admin(user):
    """Check if a user has admin role"""
    return user.role == 'admin'

# --------------------------------------
# GET ALL LABS
# --------------------------------------
def get_labs(request):
    """Return all labs belonging to the logged-in user"""
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    try:
        labs = Lab.objects.filter(owner=user).values('id', 'name', 'location', 'owner__username', 'created_at')
        return JsonResponse(list(labs), safe=False, status=200)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# --------------------------------------
# GET SINGLE LAB
# --------------------------------------
def get_lab_detail(request, lab_id):
    """Return single lab details only if it belongs to the logged-in user"""
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    try:
        lab = Lab.objects.values('id', 'name', 'location', 'owner__username', 'created_at').get(id=lab_id, owner=user)
        return JsonResponse(lab, safe=False, status=200)
    except Lab.DoesNotExist:
        return JsonResponse({'error': 'Lab not found or access denied'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# --------------------------------------
# CREATE LAB
# --------------------------------------
@csrf_exempt
def create_lab(request):
    """Create new lab (only for logged-in admin)"""
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=405)

    try:
        data = json.loads(request.body)
        name = data.get('name')
        location = data.get('location')

        if not all([name, location]):
            return JsonResponse({'error': 'Missing required fields'}, status=400)

        # Only admin can create
        if not is_admin(user):
            return JsonResponse({'error': 'Only admins can create labs'}, status=403)

        lab = Lab.objects.create(
            name=name,
            location=location,
            owner=user,
            created_at=now()
        )
        return JsonResponse({'message': 'Lab created successfully', 'lab_id': lab.id}, status=201)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON data'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# --------------------------------------
# UPDATE LAB
# --------------------------------------
@csrf_exempt
def update_lab(request, lab_id):
    """Update lab details only if owned by the logged-in user"""
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    if request.method not in ['PUT', 'PATCH']:
        return JsonResponse({'error': 'Invalid request method'}, status=405)

    try:
        lab = Lab.objects.get(id=lab_id, owner=user)
        data = json.loads(request.body)

        lab.name = data.get('name', lab.name)
        lab.location = data.get('location', lab.location)
        lab.save()

        return JsonResponse({'message': 'Lab updated successfully'}, status=200)
    except Lab.DoesNotExist:
        return JsonResponse({'error': 'Lab not found or access denied'}, status=404)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON data'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# --------------------------------------
# DELETE LAB
# --------------------------------------
@csrf_exempt
def delete_lab(request, lab_id):
    """Delete a lab only if owned by the logged-in user"""
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    if request.method != 'DELETE':
        return JsonResponse({'error': 'Invalid request method'}, status=405)

    try:
        lab = Lab.objects.get(id=lab_id, owner=user)
        lab.delete()
        return JsonResponse({'message': 'Lab deleted successfully'}, status=200)
    except Lab.DoesNotExist:
        return JsonResponse({'error': 'Lab not found or access denied'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# ---------------------------------------------
#              summary
# ---------------------------------------------
@login_required
def lab_summary(request):
    labs = Lab.objects.filter(owner=request.user)
    summary_data = []

    for lab in labs:
        total_staff = Staff.objects.filter(labs=lab).count()
        total_resources = Resource.objects.filter(lab=lab).count()

        summary_data.append({
            'lab_name': lab.name,
            'total_staff': total_staff,
            'total_resources': total_resources,
        })

    return JsonResponse(summary_data, safe=False)






# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from django.utils.timezone import now
# from .models import Lab
# from accounts.models import CustomUser
# import json

# # --------------------------------------
# # Helper function (optional reuse)
# # --------------------------------------
# def is_admin(user):
#     """Check if a user has admin role"""
#     return user.role == 'admin'


# # --------------------------------------
# # READ ALL LABS
# # --------------------------------------
# def get_labs(request):
#     """Return all labs"""
#     try:
#         labs = Lab.objects.all().values('id', 'name', 'location', 'owner__username', 'created_at')
#         return JsonResponse(list(labs), safe=False, status=200)
#     except Exception as e:
#         return JsonResponse({'error': str(e)}, status=500)


# # --------------------------------------
# # READ SINGLE LAB
# # --------------------------------------
# def get_lab_detail(request, lab_id):
#     """Return single lab details"""
#     try:
#         lab = Lab.objects.values('id', 'name', 'location', 'owner__username', 'created_at').get(id=lab_id)
#         return JsonResponse(lab, safe=False, status=200)
#     except Lab.DoesNotExist:
#         return JsonResponse({'error': 'Lab not found'}, status=404)
#     except Exception as e:
#         return JsonResponse({'error': str(e)}, status=500)


# # --------------------------------------
# # CREATE LAB
# # --------------------------------------
# @csrf_exempt
# def create_lab(request):
#     """Create new lab (admin only)"""
#     if request.method != 'POST':
#         return JsonResponse({'error': 'Invalid request method'}, status=405)

#     try:
#         data = json.loads(request.body)
#         name = data.get('name')
#         location = data.get('location')
#         owner_username = data.get('owner')

#         if not all([name, location, owner_username]):
#             return JsonResponse({'error': 'Missing required fields'}, status=400)

#         owner = CustomUser.objects.filter(username=owner_username).first()
#         if not owner or not is_admin(owner):
#             return JsonResponse({'error': 'Valid admin owner required'}, status=400)

#         lab = Lab.objects.create(
#             name=name,
#             location=location,
#             owner=owner,
#             created_at=now()
#         )
#         return JsonResponse({'message': 'Lab created successfully', 'lab_id': lab.id}, status=201)

#     except json.JSONDecodeError:
#         return JsonResponse({'error': 'Invalid JSON data'}, status=400)
#     except Exception as e:
#         return JsonResponse({'error': str(e)}, status=500)


# # --------------------------------------
# # UPDATE LAB
# # --------------------------------------
# @csrf_exempt
# def update_lab(request, lab_id):
#     """Update lab details (admin only)"""
#     if request.method not in ['PUT', 'PATCH']:
#         return JsonResponse({'error': 'Invalid request method'}, status=405)

#     try:
#         lab = Lab.objects.get(id=lab_id)
#         data = json.loads(request.body)

#         lab.name = data.get('name', lab.name)
#         lab.location = data.get('location', lab.location)
#         lab.save()

#         return JsonResponse({'message': 'Lab updated successfully'}, status=200)
#     except Lab.DoesNotExist:
#         return JsonResponse({'error': 'Lab not found'}, status=404)
#     except json.JSONDecodeError:
#         return JsonResponse({'error': 'Invalid JSON data'}, status=400)
#     except Exception as e:
#         return JsonResponse({'error': str(e)}, status=500)


# # --------------------------------------
# # DELETE LAB
# # --------------------------------------
# @csrf_exempt
# def delete_lab(request, lab_id):
#     """Delete a lab (admin only)"""
#     if request.method != 'DELETE':
#         return JsonResponse({'error': 'Invalid request method'}, status=405)

#     try:
#         lab = Lab.objects.get(id=lab_id)
#         lab.delete()
#         return JsonResponse({'message': 'Lab deleted successfully'}, status=200)
#     except Lab.DoesNotExist:
#         return JsonResponse({'error': 'Lab not found'}, status=404)
#     except Exception as e:
#         return JsonResponse({'error': str(e)}, status=500)













# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from django.utils.timezone import now
# from .models import Lab
# from accounts.models import CustomUser
# import json

# # -------------------------------
# # READ ALL LABS
# # -------------------------------
# def get_labs(request):
#     labs = Lab.objects.all().values('id', 'name', 'location', 'owner__username', 'created_at')
#     return JsonResponse(list(labs), safe=False)


# # -------------------------------
# # READ SINGLE LAB
# # -------------------------------
# def get_lab_detail(request, lab_id):
#     try:
#         lab = Lab.objects.values('id', 'name', 'location', 'owner__username', 'created_at').get(id=lab_id)
#         return JsonResponse(lab, safe=False)
#     except Lab.DoesNotExist:
#         return JsonResponse({'error': 'Lab not found'}, status=404)


# # -------------------------------
# # CREATE LAB
# # -------------------------------
# @csrf_exempt
# def create_lab(request):
#     if request.method == 'POST':
#         try:
#             data = json.loads(request.body)
#             name = data.get('name')
#             location = data.get('location')
#             owner_username = data.get('owner')  # owner username from request

#             owner = CustomUser.objects.filter(username=owner_username).first()
#             if not owner:
#                 return JsonResponse({'error': 'Owner not found'}, status=400)

#             lab = Lab.objects.create(
#                 name=name,
#                 location=location,
#                 owner=owner,
#                 created_at=now()
#             )
#             return JsonResponse({'message': 'Lab created successfully', 'lab_id': lab.id})
#         except Exception as e:
#             return JsonResponse({'error': str(e)}, status=400)

#     return JsonResponse({'error': 'Invalid request method'}, status=405)


# # -------------------------------
# # UPDATE LAB
# # -------------------------------
# @csrf_exempt
# def update_lab(request, lab_id):
#     if request.method in ['PUT', 'PATCH']:
#         try:
#             lab = Lab.objects.get(id=lab_id)
#             data = json.loads(request.body)

#             lab.name = data.get('name', lab.name)
#             lab.location = data.get('location', lab.location)
#             lab.save()

#             return JsonResponse({'message': 'Lab updated successfully'})
#         except Lab.DoesNotExist:
#             return JsonResponse({'error': 'Lab not found'}, status=404)
#         except Exception as e:
#             return JsonResponse({'error': str(e)}, status=400)

#     return JsonResponse({'error': 'Invalid request method'}, status=405)


# # -------------------------------
# # DELETE LAB
# # -------------------------------
# @csrf_exempt
# def delete_lab(request, lab_id):
#     if request.method == 'DELETE':
#         try:
#             lab = Lab.objects.get(id=lab_id)
#             lab.delete()
#             return JsonResponse({'message': 'Lab deleted successfully'})
#         except Lab.DoesNotExist:
#             return JsonResponse({'error': 'Lab not found'}, status=404)
#     return JsonResponse({'error': 'Invalid request method'}, status=405)
