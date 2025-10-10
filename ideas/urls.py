from django.urls import path
from .views import IdeaListView, IdeaDetailView, VoteView, CommentListCreateView, CommentDetailView, HomePageView

urlpatterns = [
    path("ideas/", IdeaListView.as_view(), name="idea-list"),
    path("ideas/<int:pk>/", IdeaDetailView.as_view(), name="idea-detail"),
    path("ideas/vote/", VoteView.as_view(), name="idea-vote"),
    path("ideas/<int:idea_id>/comments/", CommentListCreateView.as_view(), name="comment-list-create"),
    path("comments/<int:pk>/", CommentDetailView.as_view(), name="comment-detail"),
    path("home/", HomePageView.as_view(), name="home"),
]