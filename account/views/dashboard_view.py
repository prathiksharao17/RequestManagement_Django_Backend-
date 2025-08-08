# account/api_views.py

from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from account.models import Request
from account.serializers.dashboard_serializer import RequestSerializer

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_all_requests_view(request):
    # Get all requests for the logged-in user
    requests = Request.objects.filter(user=request.user)
    serializer = RequestSerializer(requests, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_request_view(request):
    # Create a new request
    serializer = RequestSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=request.user)  # Set the user to the logged-in user
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_request_view(request, request_id):
    # Update an existing request
    try:
        request_instance = Request.objects.get(id=request_id, user=request.user)
    except Request.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    serializer = RequestSerializer(request_instance, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def cancel_request_view(request, request_id):
    # Cancel a request (soft delete)
    try:
        request_instance = Request.objects.get(id=request_id, user=request.user)
        request_instance.is_active = False  # Mark the request as canceled
        request_instance.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
    except Request.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)