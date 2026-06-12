from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.timezone import now
from .models import Staff
from labs.models import Lab
import json
from django.shortcuts import render
from django.db.models import Prefetch

def staff_page(request):
    return render(request, 'staff.html')



# -------------------------------------
# GET ALL STAFF
# -------------------------------------

from django.db.models import Prefetch

def get_all_staff(request):
    """Return all staff linked to labs owned by the logged-in user, with lab names included"""
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    try:
        # Fetch labs owned by user
        user_labs = Lab.objects.filter(owner=user)
        
        # Filter staff linked to user's labs
        staff_queryset = Staff.objects.filter(labs__in=user_labs).distinct().prefetch_related(
            Prefetch('labs', queryset=user_labs)
        )

        # Force evaluation to avoid lazy-loading issues
        staff_queryset = list(staff_queryset)

        staff_data = [
            {
                'id': s.id,
                'full_name': s.full_name,
                'email': s.email,
                'phone': s.phone,
                'role': s.role,
                'labs': [{'id': l.id, 'name': l.name} for l in s.labs.all()],
                'created_at': s.created_at,
            }
            for s in staff_queryset
        ]

        return JsonResponse(staff_data, safe=False, status=200)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# def get_all_staff(request):
#     """Return all staff linked to labs owned by the logged-in user, with lab names included"""
#     user = request.user
#     if not user.is_authenticated:
#         return JsonResponse({'error': 'Authentication required'}, status=401)

#     try:
#         labs = Lab.objects.filter(owner=user)
#         # staff_queryset = Staff.objects.filter(labs__in=labs).distinct().prefetch_related('labs')
#         staff_queryset = Staff.objects.prefetch_related(
#             Prefetch('labs', queryset=Lab.objects.all())).distinct()
        
#          # Convert to list to force evaluation immediately
#         staff_queryset = list(staff_queryset)

#         staff_data = [
#             {
#                 'id': s.id,
#                 'full_name': s.full_name,
#                 'email': s.email,
#                 'phone': s.phone,
#                 'role': s.role,
#                 'labs': [{'id': l.id, 'name': l.name} for l in s.labs.all()],
#                 'created_at': s.created_at,
#             }
#             for s in staff_queryset
#         ]

#         return JsonResponse(staff_data, safe=False, status=200)
#     except Exception as e:
#         return JsonResponse({'error': str(e)}, status=500)



# def get_all_staff(request):
#     """Return all staff linked to labs owned by the logged-in user"""
#     user = request.user
#     if not user.is_authenticated:
#         return JsonResponse({'error': 'Authentication required'}, status=401)

#     try:
#         labs = Lab.objects.filter(owner=user)
#         staff = Staff.objects.filter(labs__in=labs).distinct().values(
#     'id',
#     'full_name',
#     'email',
#     'phone',
#     'role',
#     'labs',
#     'created_at',
# )

#         return JsonResponse(list(staff), safe=False, status=200)
#     except Exception as e:
#         return JsonResponse({'error': str(e)}, status=500)

# -------------------------------------
# GET SINGLE STAFF
# -------------------------------------
def get_staff_detail(request, staff_id):
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    try:
        staff = Staff.objects.get(id=staff_id, labs__owner=user)
        data = {
            'id': staff.id,
            'full_name': staff.full_name,
            'email': staff.email,
            'phone': staff.phone,
            'role': staff.role,
            'labs': [lab.name for lab in staff.labs.filter(owner=user)],
            'created_at': staff.created_at,
            'updated_at': staff.updated_at,
        }
        return JsonResponse(data, safe=False)
    except Staff.DoesNotExist:
        return JsonResponse({'error': 'Staff not found or access denied'}, status=404)

# -------------------------------------
# CREATE STAFF
# -------------------------------------
@csrf_exempt
def create_staff(request):
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            name = data.get('full_name')
            email = data.get('email')
            phone = data.get('phone')
            role = data.get('role')
            lab_ids = data.get('labs', [])

            # Ensure labs belong to user
            labs = Lab.objects.filter(id__in=lab_ids, owner=user)
            if len(labs) != len(lab_ids):
                return JsonResponse({'error': 'One or more labs not found or access denied'}, status=403)

            staff = Staff.objects.create(
                full_name=name,
                email=email,
                phone=phone,
                role=role,
                created_at=now()
            )
            staff.labs.set(labs)
            staff.save()

            return JsonResponse({'message': 'Staff created successfully', 'staff_id': staff.id}, status=201)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

    return JsonResponse({'error': 'Invalid request method'}, status=405)

# -------------------------------------
# UPDATE STAFF
# -------------------------------------
@csrf_exempt
def update_staff(request, staff_id):
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    if request.method in ['PUT', 'PATCH']:
        try:
            staff = Staff.objects.get(id=staff_id, labs__owner=user)
            data = json.loads(request.body)

            staff.full_name = data.get('full_name', staff.full_name)
            staff.email = data.get('email', staff.email)
            staff.phone = data.get('phone', staff.phone)
            staff.role = data.get('role', staff.role)

            lab_ids = data.get('labs')
            if lab_ids is not None:
                labs = Lab.objects.filter(id__in=lab_ids, owner=user)
                if len(labs) != len(lab_ids):
                    return JsonResponse({'error': 'One or more labs not found or access denied'}, status=403)
                staff.labs.set(labs)

            staff.save()
            return JsonResponse({'message': 'Staff updated successfully'}, status=200)
        except Staff.DoesNotExist:
            return JsonResponse({'error': 'Staff not found or access denied'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

    return JsonResponse({'error': 'Invalid request method'}, status=405)

# -------------------------------------
# DELETE STAFF
# -------------------------------------
@csrf_exempt
def delete_staff(request, staff_id):
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    if request.method == 'DELETE':
        try:
            staff = Staff.objects.get(id=staff_id, labs__owner=user)
            staff.delete()
            return JsonResponse({'message': 'Staff deleted successfully'}, status=200)
        except Staff.DoesNotExist:
            return JsonResponse({'error': 'Staff not found or access denied'}, status=404)

    return JsonResponse({'error': 'Invalid request method'}, status=405)





