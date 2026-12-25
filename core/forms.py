from django import forms
from .models import ContactMessage, BlogPost, SiteFAQ

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'message']


class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ['title', 'slug', 'cover_image', 'excerpt', 'content', 'is_published']

class SiteFAQForm(forms.ModelForm):
    class Meta:
        model = SiteFAQ
        fields = ['question', 'answer', 'order']