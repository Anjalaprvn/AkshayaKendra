from django.urls import path
from output_document import views


urlpatterns = [
    path('postOutputDocByStaff/', views.post_document),
    path('downloadOutputDoc/', views.downloadOutputDoc),
    path('viewallDocByStaff/', views.viewAllDocByStaff),
    path('viewDocFormbyStaff/', views.viewdocformbystaff),
    path('viewUploadedFilesStaff/', views.view_uploaded_files_staff),
    path('viewDocumentDetail/<int:id>/', views.view_document_detail, name='view_document_detail'),
    path('editDocument/<int:id>/', views.edit_document, name='edit_document'),
    path('deleteDocument/<int:id>/', views.delete_document, name='delete_document'),
    path('viewFile/<int:id>/', views.view_uploaded_file, name='view_uploaded_file'),
]
