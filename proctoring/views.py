import base64
import cv2
import numpy as np

from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone

from results.models import ExamAttempt
from .models import ProctoringLog


@login_required
@require_POST
def webcam_monitor_view(request):
    if request.user.userprofile.role != 'STUDENT':
        return JsonResponse({'error': 'Access denied'}, status=403)

    attempt_id = request.POST.get('attempt_id')

    attempt = ExamAttempt.objects.filter(
        id=attempt_id,
        student=request.user,
        is_submitted=False
    ).select_related('exam').first()

    if not attempt:
        return JsonResponse({'error': 'Invalid attempt'}, status=400)

    activity = request.POST.get('activity_type')

    if activity == 'TAB_SWITCH':
        ProctoringLog.objects.create(
            student=request.user,
            exam=attempt.exam,
            activity_type='TAB_SWITCH',
            description='Student switched browser tab.'
        )
        return JsonResponse({'success': True})

    image_data = request.POST.get('image')

    if not image_data or ',' not in image_data:
        return JsonResponse({'error': 'Image missing'}, status=400)

    try:
        image_bytes = base64.b64decode(image_data.split(',')[1])
        image_array = np.frombuffer(image_bytes, dtype=np.uint8)
        frame = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if frame is None:
            return JsonResponse({'error': 'Invalid image'}, status=400)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades +
            'haarcascade_frontalface_default.xml'
        )

        faces = cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40)
        )

        violation = None

        if len(faces) == 0:
            violation = ('NO_FACE', 'No face detected.')

        elif len(faces) > 1:
            violation = ('MULTIPLE_FACES', 'Multiple faces detected.')

        else:
            x, y, width, height = faces[0]
            center = x + width / 2

        if abs(center - frame.shape[1] / 2) > frame.shape[1] * 0.25:
                violation = ('LOOKING_AWAY', 'Face moved away from camera center.')

        if violation:
            recent_log = ProctoringLog.objects.filter(
            student=request.user,
            exam=attempt.exam,
            activity_type=violation[0],
            timestamp__gte=timezone.now() - timedelta(seconds=15)
        ).exists()

        if not recent_log:
           ProctoringLog.objects.create(
             student=request.user,
             exam=attempt.exam,
             activity_type=violation[0],
             description=violation[1]
            )
           return JsonResponse({
            'success': True,
            'faces_detected': len(faces),
            'violation': violation[0] if violation else None
        })

    except Exception as e:
        print("WEBCAM DETECTION ERROR:", str(e))
        return JsonResponse({
              'error': str(e)
        }, status=400)

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .serializers import ProctoringLogSerializer


class ProctoringLogListView(generics.ListAPIView):
    serializer_class = ProctoringLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProctoringLog.objects.filter(
            student=self.request.user
        )
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden


@login_required
def proctoring_reports_view(request):
    role = request.user.userprofile.role

    if role not in ['ADMIN', 'FACULTY']:
        return HttpResponseForbidden("Access denied.")

    logs = ProctoringLog.objects.select_related(
        'student', 'exam'
    ).order_by('-timestamp')

    if role == 'FACULTY':
        logs = logs.filter(exam__created_by=request.user)

    return render(
        request,
        'proctoring_reports.html',
        {'logs': logs}
    )