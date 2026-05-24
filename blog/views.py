import json
import requests
from datetime import datetime, timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

from .models import Post, Category, Comment, Employee, Position
from .forms import RegisterForm, PostForm, CommentForm, EmployeeForm, CategoryForm


# ─── helpers ─────────────────────────────────────────────────────────────────

def staff_required(user):
    return user.is_authenticated and user.is_staff


def _send_tg(chat_id, text):
    token = settings.TELEGRAM_BOT_TOKEN
    if not token:
        return
    try:
        requests.post(
            f'https://api.telegram.org/bot{token}/sendMessage',
            json={'chat_id': chat_id, 'text': text, 'parse_mode': 'HTML'},
            timeout=8,
        )
    except Exception:
        pass


def _notify_post(post):
    chat = settings.TELEGRAM_CHAT_ID
    if not settings.TELEGRAM_BOT_TOKEN or not chat:
        return
    pos = post.get_author_position()
    pos_line = f'\n💼 {pos}' if pos else ''
    cat_name = post.category.name if post.category else '—'
    text = (
        f'📢 <b>Yangi post!</b>\n\n'
        f'📌 <b>{post.title}</b>\n\n'
        f'{post.content[:300]}{"…" if len(post.content) > 300 else ""}\n\n'
        f'✍️ {post.author.get_full_name() or post.author.username}{pos_line}\n'
        f'📂 {cat_name}\n'
        f'🔗 {settings.SITE_URL}/post/{post.pk}/'
    )
    _send_tg(chat, text)


# ─── telegram webhook ────────────────────────────────────────────────────────

@csrf_exempt
def telegram_webhook(request):
    if request.method != 'POST':
        return HttpResponse('ok')
    try:
        data = json.loads(request.body)
        msg = data.get('message', {})
        chat_id = msg.get('chat', {}).get('id')
        text = msg.get('text', '').strip()
        if not chat_id or not text:
            return JsonResponse({'ok': True})

        if text == '/start':
            reply = (
                '🤖 <b>KBlog Botiga Xush Kelibsiz!</b>\n\n'
                '/postlar — So\'nggi postlar\n'
                '/xodimlar — Xodimlar ro\'yxati\n'
                '/statistika — Statistika'
            )
        elif text == '/postlar':
            posts = Post.objects.filter(is_published=True).order_by('-date_posted')[:5]
            if posts:
                reply = '📖 <b>So\'nggi postlar:</b>\n\n'
                for p in posts:
                    name = p.author.get_full_name() or p.author.username
                    pos = p.get_author_position()
                    pos_t = f' ({pos})' if pos else ''
                    reply += f'• <b>{p.title}</b>\n  ✍️ {name}{pos_t}\n  🔗 {settings.SITE_URL}/post/{p.pk}/\n\n'
            else:
                reply = '📭 Hozircha postlar yo\'q.'
        elif text == '/xodimlar':
            emps = Employee.objects.filter(is_active=True).select_related('position')[:15]
            if emps:
                reply = '👥 <b>Xodimlar:</b>\n\n'
                for e in emps:
                    p = e.position.name if e.position else '—'
                    reply += f'• {e.full_name} — <i>{p}</i>\n'
            else:
                reply = '👤 Xodimlar yo\'q.'
        elif text == '/statistika':
            tp = Post.objects.filter(is_published=True).count()
            tc = Comment.objects.count()
            te = Employee.objects.filter(is_active=True).count()
            rp = Post.objects.filter(date_posted__gte=datetime.now() - timedelta(days=30)).count()
            reply = (
                f'📊 <b>Statistika:</b>\n\n'
                f'📝 Postlar: <b>{tp}</b>\n'
                f'💬 Izohlar: <b>{tc}</b>\n'
                f'👥 Xodimlar: <b>{te}</b>\n'
                f'📅 30 kunda: <b>{rp}</b> ta\n\n'
                f'🔗 {settings.SITE_URL}'
            )
        else:
            reply = '❓ Buyruq noto\'g\'ri. /start ni bosing.'

        _send_tg(chat_id, reply)
        return JsonResponse({'ok': True})
    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)})


# ─── auth ────────────────────────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        return redirect('home')
    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect(request.GET.get('next', 'home'))
    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


# ─── public ──────────────────────────────────────────────────────────────────

def home(request):
    qs = Post.objects.filter(is_published=True).select_related(
        'author', 'category',
        'author__employee_profile', 'author__employee_profile__position'
    )
    categories = Category.objects.annotate(cnt=Count('post')).order_by('-cnt')[:10]
    paginator = Paginator(qs, 7)
    posts = paginator.get_page(request.GET.get('page'))
    return render(request, 'blog/home.html', {'posts': posts, 'categories': categories})


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk, is_published=True)
    Post.objects.filter(pk=pk).update(views=post.views + 1)
    post.views += 1

    related = []
    if post.category:
        related = Post.objects.filter(
            category=post.category, is_published=True
        ).exclude(pk=pk).select_related('author')[:3]

    comments = post.comments.all()

    form = CommentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        c = form.save(commit=False)
        c.post = post
        c.save()
        messages.success(request, 'Izohingiz qo\'shildi!')
        return redirect('post-detail', pk=pk)

    return render(request, 'blog/post_detail.html', {
        'post': post,
        'related': related,
        'comments': comments,
        'form': form,
    })


def category_view(request, slug):
    cat = get_object_or_404(Category, slug=slug)
    posts = Post.objects.filter(category=cat, is_published=True).select_related(
        'author', 'author__employee_profile', 'author__employee_profile__position'
    )
    cats = Category.objects.annotate(cnt=Count('post'))
    return render(request, 'blog/category.html', {'cat': cat, 'posts': posts, 'cats': cats})


def search_view(request):
    q = request.GET.get('q', '').strip()
    posts = []
    if q:
        posts = Post.objects.filter(
            Q(title__icontains=q) | Q(content__icontains=q), is_published=True
        ).select_related('author', 'category',
                         'author__employee_profile', 'author__employee_profile__position')
    return render(request, 'blog/search.html', {'posts': posts, 'q': q})


def employees_view(request):
    employees = Employee.objects.filter(is_active=True).select_related('position').order_by(
        'position__order', 'full_name'
    )
    positions = Position.objects.filter(employee__is_active=True).distinct()
    return render(request, 'blog/employees.html', {'employees': employees, 'positions': positions})


# ─── admin panel ─────────────────────────────────────────────────────────────

@user_passes_test(staff_required, login_url='/login/')
def panel_dashboard(request):
    ctx = {
        'total_posts': Post.objects.count(),
        'pub_posts': Post.objects.filter(is_published=True).count(),
        'total_comments': Comment.objects.count(),
        'total_employees': Employee.objects.filter(is_active=True).count(),
        'total_cats': Category.objects.count(),
        'month_posts': Post.objects.filter(
            date_posted__gte=datetime.now() - timedelta(days=30)
        ).count(),
        'cat_stats': Category.objects.annotate(cnt=Count('post')).order_by('-cnt')[:7],
        'author_stats': User.objects.annotate(cnt=Count('post')).filter(cnt__gt=0).order_by('-cnt')[:5],
        'recent_posts': Post.objects.select_related('author', 'category').order_by('-date_posted')[:6],
    }
    return render(request, 'admin_panel/dashboard.html', ctx)


@user_passes_test(staff_required, login_url='/login/')
def panel_posts(request):
    posts = Post.objects.select_related(
        'author', 'category',
        'author__employee_profile', 'author__employee_profile__position'
    ).order_by('-date_posted')
    return render(request, 'admin_panel/posts.html', {'posts': posts})


@user_passes_test(staff_required, login_url='/login/')
def panel_post_create(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        if post.is_published:
            _notify_post(post)
        messages.success(request, f'"{post.title}" qo\'shildi!')
        return redirect('panel-posts')
    return render(request, 'admin_panel/post_form.html', {'form': form, 'action': 'Yangi post'})


@user_passes_test(staff_required, login_url='/login/')
def panel_post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Post yangilandi!')
        return redirect('panel-posts')
    return render(request, 'admin_panel/post_form.html', {'form': form, 'post': post, 'action': 'Tahrirlash'})


@user_passes_test(staff_required, login_url='/login/')
def panel_post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Post o\'chirildi!')
        return redirect('panel-posts')
    return render(request, 'admin_panel/delete_confirm.html', {'obj': post, 'kind': 'post'})


@user_passes_test(staff_required, login_url='/login/')
def panel_employees(request):
    employees = Employee.objects.select_related('user', 'position').order_by('position__order', 'full_name')
    return render(request, 'admin_panel/employees.html', {'employees': employees})


@user_passes_test(staff_required, login_url='/login/')
def panel_employee_create(request):
    form = EmployeeForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Xodim qo\'shildi!')
        return redirect('panel-employees')
    return render(request, 'admin_panel/employee_form.html', {'form': form, 'action': 'Yangi xodim'})


@user_passes_test(staff_required, login_url='/login/')
def panel_employee_edit(request, pk):
    emp = get_object_or_404(Employee, pk=pk)
    form = EmployeeForm(request.POST or None, request.FILES or None, instance=emp)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Xodim yangilandi!')
        return redirect('panel-employees')
    return render(request, 'admin_panel/employee_form.html', {'form': form, 'emp': emp, 'action': 'Tahrirlash'})


@user_passes_test(staff_required, login_url='/login/')
def panel_employee_delete(request, pk):
    emp = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        emp.delete()
        messages.success(request, 'Xodim o\'chirildi!')
        return redirect('panel-employees')
    return render(request, 'admin_panel/delete_confirm.html', {'obj': emp, 'kind': 'xodim'})


@user_passes_test(staff_required, login_url='/login/')
def panel_categories(request):
    cats = Category.objects.annotate(cnt=Count('post'))
    form = CategoryForm()
    return render(request, 'admin_panel/categories.html', {'cats': cats, 'form': form})


@user_passes_test(staff_required, login_url='/login/')
def panel_category_create(request):
    form = CategoryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Kategoriya qo\'shildi!')
        return redirect('panel-categories')
    cats = Category.objects.annotate(cnt=Count('post'))
    return render(request, 'admin_panel/categories.html', {'cats': cats, 'form': form})


@user_passes_test(staff_required, login_url='/login/')
def panel_category_delete(request, pk):
    cat = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        cat.delete()
        messages.success(request, 'Kategoriya o\'chirildi!')
        return redirect('panel-categories')
    return render(request, 'admin_panel/delete_confirm.html', {'obj': cat, 'kind': 'kategoriya'})
