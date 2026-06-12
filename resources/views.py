from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.exceptions import ObjectDoesNotExist
import json
from .models import Resource
from labs.models import Lab
from django.contrib.auth import get_user_model
from django.shortcuts import render


def resources_page(request):
    return render(request, 'resources.html')


User = get_user_model()


@csrf_exempt
@require_http_methods(["GET", "POST"])
def resource_list(request):
    """
    GET  -> List all resources for the logged-in admin (their own labs only)
    POST -> Create a new resource (must belong to one of the admin's labs)
    """
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    # GET all resources for admin's labs
    if request.method == "GET":
        labs = Lab.objects.filter(owner=user)
        resources = Resource.objects.filter(lab__in=labs)
        data = [
            {
                "id": r.id,
                "name": r.name,
                "type": r.resource_type,
                "quantity": r.quantity,
                "lab": r.lab.name,
                "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            }
            for r in resources
        ]
        return JsonResponse(data, safe=False)

    # POST -> create a new resource
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))
            name = data.get("name")
            resource_type = data.get("resource_type", "hardware")
            quantity = data.get("quantity", 1)
            lab_id = data.get("lab")

            if not all([name, lab_id]):
                return JsonResponse({"error": "Missing required fields"}, status=400)

            # Ensure lab_id is integer
            try:
                lab_id = int(lab_id)
            except ValueError:
                return JsonResponse({"error": "Invalid lab ID"}, status=400)

            try:
                lab = Lab.objects.get(id=lab_id)
            except Lab.DoesNotExist:
                return JsonResponse({"error": "Lab not found"}, status=404)

            # 🔒 Ownership validation
            if lab.owner != user:
                return JsonResponse({"error": "You can only add resources to your own labs."}, status=403)

            resource = Resource.objects.create(
                name=name,
                resource_type=resource_type,
                quantity=quantity,
                lab=lab
            )

            return JsonResponse({
                "message": "Resource created successfully",
                "resource": {
                    "id": resource.id,
                    "name": resource.name,
                    "type": resource.resource_type,
                    "quantity": resource.quantity,
                    "lab": resource.lab.name,
                }
            }, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def resource_detail(request, resource_id):
    """
    GET    -> Retrieve specific resource
    PUT    -> Update resource (only if belongs to admin's lab)
    DELETE -> Delete resource (only if belongs to admin's lab)
    """
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    try:
        resource = Resource.objects.select_related('lab').get(id=resource_id)
    except Resource.DoesNotExist:
        return JsonResponse({"error": "Resource not found"}, status=404)

    # 🔒 Ensure only lab owner can view/update/delete
    if resource.lab.owner != user:
        return JsonResponse({"error": "You can only manage your own resources."}, status=403)

    # if request.method == "GET":
    #     data = {
    #         "id": resource.id,
    #         "name": resource.name,
    #         "type": resource.resource_type,
    #         "quantity": resource.quantity,
    #         "lab": resource.lab.name,
    #     }
    #     return JsonResponse(data)

    if request.method == "GET":
        data = {
            "id": resource.id,
            "name": resource.name,
            "type": resource.resource_type,
            "quantity": resource.quantity,
            "lab": resource.lab.name,
            "lab_id": resource.lab.id,   # <--- add this
        }
        return JsonResponse(data)


    if request.method == "PUT":
        try:
            data = json.loads(request.body.decode("utf-8"))
            resource.name = data.get("name", resource.name)
            resource.resource_type = data.get("resource_type", resource.resource_type)
            resource.quantity = data.get("quantity", resource.quantity)
            lab_id = data.get("lab")
            if lab_id:
                try:
                    lab = Lab.objects.get(id=int(lab_id))
                    if lab.owner != user:
                        return JsonResponse({"error": "Cannot assign resource to other user's lab"}, status=403)
                    resource.lab = lab
                except Lab.DoesNotExist:
                    return JsonResponse({"error": "Lab not found"}, status=404)

            resource.save()
            return JsonResponse({"message": "Resource updated successfully"})
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    if request.method == "DELETE":
        resource.delete()
        return JsonResponse({"message": "Resource deleted successfully"})












# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from django.views.decorators.http import require_http_methods
# from django.utils.decorators import method_decorator
# from django.core.exceptions import ObjectDoesNotExist
# import json

# from .models import Resource
# from labs.models import Lab


# @csrf_exempt
# @require_http_methods(["GET", "POST"])
# def resource_list(request):
#     """
#     GET  -> List all resources for the logged-in admin (their own labs only)
#     POST -> Create a new resource (must belong to one of the admin's labs)
#     """
#     user = request.user

#     # GET all resources for admin's labs
#     if request.method == "GET":
#         labs = Lab.objects.filter(owner=user)
#         resources = Resource.objects.filter(lab__in=labs)
#         data = [
#             {
#                 "id": r.id,
#                 "name": r.name,
#                 "type": r.resource_type,
#                 "quantity": r.quantity,
#                 "lab": r.lab.name,
#                 "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S"),
#             }
#             for r in resources
#         ]
#         return JsonResponse(data, safe=False)

#     # POST -> create a new resource
#     if request.method == "POST":
#         try:
#             data = json.loads(request.body.decode("utf-8"))
#             name = data.get("name")
#             resource_type = data.get("resource_type", "hardware")
#             quantity = data.get("quantity", 1)
#             lab_id = data.get("lab")

#             if not all([name, lab_id]):
#                 return JsonResponse({"error": "Missing required fields"}, status=400)

#             lab = Lab.objects.get(id=lab_id)

#             # 🔒 Ownership validation
#             if lab.owner != user:
#                 return JsonResponse({"error": "You can only add resources to your own labs."}, status=403)

#             resource = Resource.objects.create(
#                 name=name,
#                 resource_type=resource_type,
#                 quantity=quantity,
#                 lab=lab
#             )

#             return JsonResponse({
#                 "message": "Resource created successfully",
#                 "resource": {
#                     "id": resource.id,
#                     "name": resource.name,
#                     "type": resource.resource_type,
#                     "quantity": resource.quantity,
#                     "lab": resource.lab.name,
#                 }
#             }, status=201)

#         except ObjectDoesNotExist:
#             return JsonResponse({"error": "Lab not found"}, status=404)
#         except json.JSONDecodeError:
#             return JsonResponse({"error": "Invalid JSON"}, status=400)
#         except Exception as e:
#             return JsonResponse({"error": str(e)}, status=500)


# @csrf_exempt
# @require_http_methods(["GET", "PUT", "DELETE"])
# def resource_detail(request, resource_id):
#     """
#     GET    -> Retrieve specific resource
#     PUT    -> Update resource (only if belongs to admin's lab)
#     DELETE -> Delete resource (only if belongs to admin's lab)
#     """
#     user = request.user
#     try:
#         resource = Resource.objects.select_related('lab').get(id=resource_id)
#     except Resource.DoesNotExist:
#         return JsonResponse({"error": "Resource not found"}, status=404)

#     # 🔒 Ensure only lab owner can view/update/delete
#     if resource.lab.owner != user:
#         return JsonResponse({"error": "You can only manage your own resources."}, status=403)

#     if request.method == "GET":
#         data = {
#             "id": resource.id,
#             "name": resource.name,
#             "type": resource.resource_type,
#             "quantity": resource.quantity,
#             "lab": resource.lab.name,
#         }
#         return JsonResponse(data)

#     if request.method == "PUT":
#         try:
#             data = json.loads(request.body.decode("utf-8"))
#             resource.name = data.get("name", resource.name)
#             resource.resource_type = data.get("resource_type", resource.resource_type)
#             resource.quantity = data.get("quantity", resource.quantity)
#             resource.save()
#             return JsonResponse({"message": "Resource updated successfully"})
#         except json.JSONDecodeError:
#             return JsonResponse({"error": "Invalid JSON"}, status=400)

#     if request.method == "DELETE":
#         resource.delete()
#         return JsonResponse({"message": "Resource deleted successfully"})



















# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# import json
# from .models import Resource
# from labs.models import Lab

# # -------------------------------
# # 1. GET all resources (optional filter by lab_id)
# # -------------------------------
# @csrf_exempt
# def get_resources(request):
#     if request.method == 'GET':
#         lab_id = request.GET.get('lab_id')
#         if lab_id:
#             resources = Resource.objects.filter(lab_id=lab_id)
#         else:
#             resources = Resource.objects.all()

#         data = [
#             {
#                 'id': r.id,
#                 'name': r.name,
#                 'quantity': r.quantity,
#                 'lab': r.lab.name if r.lab else None,
#                 'created_at': r.created_at
#             }
#             for r in resources
#         ]
#         return JsonResponse(data, safe=False)
#     return JsonResponse({'error': 'Invalid request method'}, status=405)


# # -------------------------------
# # 2. CREATE new resource
# # -------------------------------
# @csrf_exempt
# def create_resource(request):
#     if request.method == 'POST':
#         try:
#             data = json.loads(request.body)
#             name = data.get('name')
#             quantity = data.get('quantity')
#             lab_id = data.get('lab')

#             if not name:
#                 return JsonResponse({'error': 'Resource name is required'}, status=400)
#             if quantity is not None and int(quantity) < 0:
#                 return JsonResponse({'error': 'Quantity cannot be negative'}, status=400)

#             lab = None
#             if lab_id:
#                 try:
#                     lab = Lab.objects.get(id=lab_id)
#                 except Lab.DoesNotExist:
#                     return JsonResponse({'error': 'Lab does not exist'}, status=404)

#             resource = Resource.objects.create(name=name, quantity=quantity, lab=lab)
#             return JsonResponse({'message': 'Resource created successfully', 'id': resource.id}, status=201)
#         except json.JSONDecodeError:
#             return JsonResponse({'error': 'Invalid JSON data'}, status=400)
#     return JsonResponse({'error': 'Invalid request method'}, status=405)


# # -------------------------------
# # 3. GET single resource by ID
# # -------------------------------
# @csrf_exempt
# def get_resource_detail(request, resource_id):
#     try:
#         resource = Resource.objects.get(id=resource_id)
#     except Resource.DoesNotExist:
#         return JsonResponse({'error': 'Resource not found'}, status=404)

#     if request.method == 'GET':
#         data = {
#             'id': resource.id,
#             'name': resource.name,
#             'quantity': resource.quantity,
#             'lab': resource.lab.name if resource.lab else None,
#             'created_at': resource.created_at
#         }
#         return JsonResponse(data)
#     return JsonResponse({'error': 'Invalid request method'}, status=405)


# # -------------------------------
# # 4. UPDATE existing resource
# # -------------------------------
# @csrf_exempt
# def update_resource(request, resource_id):
#     try:
#         resource = Resource.objects.get(id=resource_id)
#     except Resource.DoesNotExist:
#         return JsonResponse({'error': 'Resource not found'}, status=404)

#     if request.method in ['PUT', 'PATCH']:
#         try:
#             data = json.loads(request.body)
#             name = data.get('name', resource.name)
#             quantity = data.get('quantity', resource.quantity)
#             lab_id = data.get('lab')

#             if not name:
#                 return JsonResponse({'error': 'Resource name is required'}, status=400)
#             if quantity is not None and int(quantity) < 0:
#                 return JsonResponse({'error': 'Quantity cannot be negative'}, status=400)

#             if lab_id:
#                 try:
#                     lab = Lab.objects.get(id=lab_id)
#                     resource.lab = lab
#                 except Lab.DoesNotExist:
#                     return JsonResponse({'error': 'Lab does not exist'}, status=404)

#             resource.name = name
#             resource.quantity = quantity
#             resource.save()
#             return JsonResponse({'message': 'Resource updated successfully'})
#         except json.JSONDecodeError:
#             return JsonResponse({'error': 'Invalid JSON data'}, status=400)
#     return JsonResponse({'error': 'Invalid request method'}, status=405)


# # -------------------------------
# # 5. DELETE resource
# # -------------------------------
# @csrf_exempt
# def delete_resource(request, resource_id):
#     try:
#         resource = Resource.objects.get(id=resource_id)
#     except Resource.DoesNotExist:
#         return JsonResponse({'error': 'Resource not found'}, status=404)

#     if request.method == 'DELETE':
#         resource.delete()
#         return JsonResponse({'message': 'Resource deleted successfully'})
#     return JsonResponse({'error': 'Invalid request method'}, status=405)
