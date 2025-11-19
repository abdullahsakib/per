from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Exam, Question, Submission, Answer


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','username','first_name','last_name','email']


class QuestionSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Question
        fields = ['id','exam','text','qtype','choices','correct_choice','marks']
        read_only_fields = ['id']


class ExamSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    class Meta:
        model = Exam
        fields = ['id','title','description','created_by','created_at','questions']
        read_only_fields = ['created_by','created_at','questions']


class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ['id','question','selected_choice','obtained_marks']


class SubmissionSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True)
    class Meta:
        model = Submission
        fields = ['id','student','exam','submitted_at','total_marks','answers']
        read_only_fields = ['student','submitted_at','total_marks']


    def create(self, validated_data):
        answers_data = validated_data.pop('answers')
        submission = Submission.objects.create(**validated_data)
        total = 0
        for a in answers_data:
            q = a['question']
            selected = a.get('selected_choice')
            obtained = 0
            if q.correct_choice == selected:
                obtained = q.marks
            Answer.objects.create(submission=submission, question=q, selected_choice=selected, obtained_marks=obtained)
            total += obtained
        submission.total_marks = total
        submission.save()
        return submission