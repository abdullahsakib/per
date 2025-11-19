from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth.models import User
from .models import Exam, Question, Submission
from .serializers import ExamSerializer, QuestionSerializer, SubmissionSerializer, UserSerializer


class IsTeacher(permissions.BasePermission):
    def has_permission(self, request, view):
        # Very simple rule: treat staff users as teachers
        return request.user and request.user.is_authenticated and request.user.is_staff

class ExamViewSet(viewsets.ModelViewSet):
    queryset = Exam.objects.all().order_by('-created_at')
    serializer_class = ExamSerializer


    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


    def get_permissions(self):
        if self.action in ['create','update','partial_update','destroy']:
            permission_classes = [IsTeacher]
        else:
            permission_classes = [permissions.IsAuthenticated]
            return [p() for p in permission_classes]

class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer


def get_permissions(self):
    if self.action in ['create','update','partial_update','destroy']:
        permission_classes = [IsTeacher]
    else:
        permission_classes = [permissions.IsAuthenticated]
        return [p() for p in permission_classes]
    
class SubmissionViewSet(viewsets.ModelViewSet):
    queryset = Submission.objects.all()
    serializer_class = SubmissionSerializer


    def get_permissions(self):
        if self.action in ['list','retrieve']:
            return [permissions.IsAuthenticated()] # students can view their submissions
        return [permissions.IsAuthenticated()]


    def create(self, request, *args, **kwargs):
        # expect payload: {"exam": exam_id, "answers": [{"question": question_id, "selected_choice": "a"}, ...]}
        data = request.data.copy()
        data['student'] = request.user.id
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        # adapt: need to convert question ids to instances manually (quick approach)
        answers_raw = data.get('answers', [])
        answers_clean = []
        from .models import Question
        for a in answers_raw:
            q = Question.objects.get(pk=a['question'])
            answers_clean.append({'question': q, 'selected_choice': a.get('selected_choice')})
        validated = {
            'student': request.user,
            'exam': Exam.objects.get(pk=data['exam']),
            'answers': answers_clean
            }
        # reuse SubmissionSerializer.create logic
        from .serializers import SubmissionSerializer as SubSer
        sub = SubSer().create(validated)
        out = SubSer(sub).data
        return Response(out, status=status.HTTP_201_CREATED)