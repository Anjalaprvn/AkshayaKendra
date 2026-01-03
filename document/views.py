from django.shortcuts import render,redirect
from document.models import Document


def add_document(request):
    if request.method == "POST":
        name = request.POST.get("name")
        if name:  # optional validation
            Document.objects.create(name=name)
            return render(request, "document/add_document.html")

    return render(request, "document/add_document.html")
