from rest_framework import generics, filters
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Q
from .models import Idea, Vote, Comment, Category
from .serializers import IdeaSerializer, IdeaDetailSerializer, VoteSerializer, CommentSerializer, CategorySerializer
from .permissions import IsAuthorOrReadOnly
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from datetime import timedelta
from django.utils import timezone


class IdeaListView(generics.ListCreateAPIView):
    serializer_class = IdeaSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category__name']
    search_fields = ["title", "description"]
    ordering_fields = ["annotated_score", "created_at"]
    ordering = ["-annotated_score"]

    def get_queryset(self):
        return (
            Idea.objects.all()
            .annotate(
                annotated_score=Count("votes", filter=Q(votes__value=1))
                - Count("votes", filter=Q(votes__value=-1))
            )
            .order_by("-annotated_score", "-created_at")
        )
    
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        ideas = self.get_serializer(page or queryset, many=True)
        categories = CategorySerializer(Category.objects.all(), many=True).data
        response = self.get_paginated_response(ideas.data)
        response.data["categories"] = categories   # ✅ inject categories cleanly
        return response

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class IdeaDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Idea.objects.all()
    serializer_class = IdeaDetailSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class VoteView(generics.CreateAPIView):
    serializer_class = VoteSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        idea = serializer.validated_data["idea"]
        value = serializer.validated_data["value"]
        user = self.request.user

        # update or create user’s vote
        Vote.objects.update_or_create(
            user=user, idea=idea, defaults={"value": value}
        )


class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        idea_id = self.kwargs.get("idea_id")
        return Comment.objects.filter(idea_id=idea_id)

    def perform_create(self, serializer):
        idea = get_object_or_404(Idea, pk=self.kwargs.get("idea_id"))
        serializer.save(author=self.request.user, idea=idea)


class CommentDetailView(generics.RetrieveDestroyAPIView):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

class HomePageView(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self, days=None, limit=None, order_by="-created_at"):
        qs = Idea.objects.all()
        if days:
            qs = qs.filter(created_at__gte=timezone.now() - timedelta(days=days))
        return (
            qs.annotate(
                annotated_score=Count("votes", filter=Q(votes__value=1))
                - Count("votes", filter=Q(votes__value=-1))
            )
            .order_by(order_by, "-created_at")[:limit]
        )

    def get(self, request):
        data = {
            "latest": IdeaSerializer(self.get_queryset(limit=20), many=True).data,
            "best_week": IdeaSerializer(self.get_queryset(days=7, limit=5, order_by="-annotated_score"), many=True).data,
            "best_month": IdeaSerializer(self.get_queryset(days=30, limit=5, order_by="-annotated_score"), many=True).data,
            "stats": {
                "total_ideas": Idea.objects.count(),
                "total_comments": Comment.objects.count(),
            },
        }
        return Response(data)