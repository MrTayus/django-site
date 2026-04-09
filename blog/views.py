from django.core.mail import send_mail
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST
from django.views.generic import ListView

from .forms import CommentForm, EmailPostForm, SearchForm
from .models import Post, Tag


def post_list(request, tag_slug=None):
    post_list_qs = Post.published.prefetch_related("tags").select_related("author")
    tag = None

    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        post_list_qs = post_list_qs.filter(tags=tag)

    paginator = Paginator(post_list_qs, 3)
    page_number = request.GET.get("page", 1)

    try:
        posts = paginator.page(page_number)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)

    return render(request, "blog/post/list.html", {"posts": posts, "tag": tag})


def post_detail(request, year, month, day, post):
    post_obj = get_object_or_404(
        Post.published.prefetch_related("tags").select_related("author"),
        status=Post.Status.PUBLISHED,
        slug=post,
        publish__year=year,
        publish__month=month,
        publish__day=day,
    )
    comments = post_obj.comments.filter(active=True)
    form = CommentForm()

    post_tags_ids = post_obj.tags.values_list("id", flat=True)
    similar_posts = (
        Post.published.filter(tags__in=post_tags_ids)
        .exclude(id=post_obj.id)
        .annotate(same_tags=Count("tags"))
        .order_by("-same_tags", "-publish")
        .distinct()[:4]
    )

    return render(
        request,
        "blog/post/detail.html",
        {"post": post_obj, "comments": comments, "form": form, "similar_posts": similar_posts},
    )


class PostListView(ListView):
    queryset = Post.published.prefetch_related("tags").select_related("author")
    context_object_name = "posts"
    paginate_by = 3
    template_name = "blog/post/list.html"


def post_share(request, post_id):
    post = get_object_or_404(Post, id=post_id, status=Post.Status.PUBLISHED)
    sent = False

    if request.method == "POST":
        form = EmailPostForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            post_url = request.build_absolute_uri(post.get_absolute_url())
            subject = f"{cd['name']} рекомендует прочитать {post.title}"
            message = f"Прочитайте {post.title} по ссылке: {post_url}\n\n"
            message += f"Комментарий от {cd['name']}: {cd['comments']}"
            send_mail(subject, message, "noreply@blog.com", [cd["to"]])
            sent = True
    else:
        form = EmailPostForm()

    return render(request, "blog/post/share.html", {"post": post, "form": form, "sent": sent})


@require_POST
def post_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id, status=Post.Status.PUBLISHED)
    comment = None
    form = CommentForm(data=request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.save()
    return render(request, "blog/post/comment.html", {"post": post, "form": form, "comment": comment})


def post_search(request):
    form = SearchForm()
    query = None
    results = []

    if "query" in request.GET:
        form = SearchForm(request.GET)
        if form.is_valid():
            query = form.cleaned_data["query"]
            results = Post.published.filter(
                Q(title__icontains=query) | Q(body__icontains=query) | Q(tags__name__icontains=query)
            ).distinct()

    return render(request, "blog/post/search.html", {"form": form, "query": query, "results": results})
