from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from packages.models import TourPackage, Enquiry
from accounts.models import CustomUser
from .models import ContactMessage, BlogPost, SiteFAQ
from .forms import ContactForm, BlogPostForm, SiteFAQForm
from packages.views import staff_required


@login_required(login_url='login_phone')
def home_view(request):
    featured_packages = TourPackage.objects.all()[:3]
    stats = {
        'travellers': CustomUser.objects.count(),
        'destinations': TourPackage.objects.count(),
        'rating': '4.9',
    }
    return render(request, 'core/home.html', {
        'featured_packages': featured_packages,
        'stats': stats,
    })


@login_required(login_url='login_phone')
def my_enquiries_view(request):
    enquiries = Enquiry.objects.filter(user=request.user).select_related('package')
    return render(request, 'core/my_enquiries.html', {'enquiries': enquiries})



def about_view(request):
    return render(request, 'core/about.html')

def blog_view(request):
    posts = BlogPost.objects.filter(is_published=True)
    return render(request, 'core/blog.html', {'posts': posts})

def blog_detail_view(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, is_published=True)
    return render(request, 'core/blog_detail.html', {'post': post})

def contact_view(request):
    submitted = False
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            submitted = True
            form = ContactForm()
    else:
        form = ContactForm()
    return render(request, 'core/contact.html', {'form': form, 'submitted': submitted})

@staff_required
def manage_blog_list_view(request):
    posts = BlogPost.objects.all()
    return render(request, 'core/admin/blog_list.html', {'posts': posts})

@staff_required
def manage_blog_add_view(request):
    if request.method == 'POST':
        form = BlogPostForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('manage_blog_list')
    else:
        form = BlogPostForm()
    return render(request, 'core/admin/blog_form.html', {'form': form, 'mode': 'Add'})

@staff_required
def manage_blog_edit_view(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    if request.method == 'POST':
        form = BlogPostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('manage_blog_list')
    else:
        form = BlogPostForm(instance=post)
    return render(request, 'core/admin/blog_form.html', {'form': form, 'mode': 'Edit'})

@staff_required
def manage_blog_delete_view(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    if request.method == 'POST':
        post.delete()
        return redirect('manage_blog_list')
    return render(request, 'core/admin/blog_confirm_delete.html', {'post': post})

def faq_view(request):
    faqs = SiteFAQ.objects.all()
    return render(request, 'core/faq.html', {'faqs': faqs})

@staff_required
def manage_sitefaq_list_view(request):
    if request.method == 'POST':
        form = SiteFAQForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('manage_sitefaq_list')
    else:
        form = SiteFAQForm()
    faqs = SiteFAQ.objects.all()
    return render(request, 'core/admin/sitefaq_list.html', {'form': form, 'faqs': faqs})

@staff_required
def manage_sitefaq_delete_view(request, faq_id):
    faq = get_object_or_404(SiteFAQ, id=faq_id)
    if request.method == 'POST':
        faq.delete()
    return redirect('manage_sitefaq_list')