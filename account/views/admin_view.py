import pandas as pd
from rest_framework import generics
from rest_framework.permissions import IsAdminUser
from account.models import CustomUser  # Adjust the import based on your file structure
from account.serializers.profile_serializer import UserProfileSerializer  # Adjust the import based on your file structure
from rest_framework.views import APIView
from import_export import resources
from rest_framework.response import Response
from django.http import HttpResponse

# Define a resource for the CustomUser model
class CustomUserResource(resources.ModelResource):
    class Meta:
        model = CustomUser
        fields = ('id', 'username', 'email', 'mobile_number')  # Specify the fields to export

class ListAllUsersView(generics.ListAPIView):
    queryset = CustomUser.objects.all()  # Get all users
    serializer_class = UserProfileSerializer  # Use the serializer to format the output
    permission_classes = [IsAdminUser]  # Only admin users can access this view

    def get(self, request, *args, **kwargs):
           if request.query_params.get('export') == 'csv':
               return self.export_csv()
           return super().get(request, *args, **kwargs)

    def export_csv(self):
           users = CustomUser.objects.all()
           data = [{
               'ID': user.id,
               'Username': user.username,
               'Email': user.email,
               'Mobile Number': user.mobile_number,
           } for user in users]

           df = pd.DataFrame(data)
           response = HttpResponse(content_type='text/csv')
           response['Content-Disposition'] = 'attachment; filename="users.csv"'
           df.to_csv(response, index=False)
           return response