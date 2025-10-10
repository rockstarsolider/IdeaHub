from rest_framework import serializers
from .models import Idea, Vote, Comment, Category

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "image"]


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.PrimaryKeyRelatedField(read_only=True)
    author_name = serializers.CharField(source="author.get_full_name", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "idea", "author", "author_name", "content", "created_at", "updated_at"]


class IdeaSerializer(serializers.ModelSerializer):
    author = serializers.PrimaryKeyRelatedField(source='author.name', read_only=True)
    score = serializers.IntegerField(read_only=True, source="annotated_score")
    image = serializers.ImageField(read_only=True) 
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Idea
        fields = ["id", "title", "description", "author", "score", "created_at", 'image', 'category']
    
    def validate_embed_code(self, value):
        if value and "aparat.com" not in value:
            raise serializers.ValidationError("Only Aparat embed codes are allowed.")
        return value


class IdeaDetailSerializer(serializers.ModelSerializer):
    author = serializers.PrimaryKeyRelatedField(source='author.name', read_only=True)
    score = serializers.IntegerField(read_only=True)
    votes = serializers.SerializerMethodField()
    comments = CommentSerializer(many=True, read_only=True)
    image = serializers.ImageField(read_only=True) 
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Idea
        fields = ["id", "title", "description", "author", "score", "votes", "embed_code", "comments", "created_at", 'image', 'category']

    def get_votes(self, obj):
        return {
            "upvotes": obj.votes.filter(value=1).count(),
            "downvotes": obj.votes.filter(value=-1).count(),
        }


class VoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vote
        fields = ["idea", "value"]