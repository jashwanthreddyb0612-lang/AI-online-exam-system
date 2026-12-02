from django.contrib import admin
from django.urls import path, include

urlpatterns = [

    # Frontend website
    path('', include('accounts.web_urls')),

    path(
    'faculty/proctoring/',include('proctoring.web_urls')),

    path(
    'admin/users/',
    include('accounts.admin_urls')
),
    

    path('faculty/exams/', include('exams.web_urls')),
    
    path('faculty/questions/', include('questions.web_urls')),
    
    path('student/results/', include('results.web_urls')),

    path('student/', include('students.web_urls')),

    # Django administration
    path('admin/', admin.site.urls),

    # Existing REST APIs
    path('api-auth/', include('rest_framework.urls')),

    path('api/accounts/', include('accounts.urls')),
    path('api/students/', include('students.urls')),
    path('api/exams/', include('exams.urls')),
    path('api/questions/', include('questions.urls')),
    path('api/results/', include('results.urls')),
    path('api/proctoring/', include('proctoring.urls')),

]