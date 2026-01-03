from django.urls import path
from . import views

urlpatterns = [
    path("post_serviceRequest/<int:id>/", views.post_serviceRequest, name="post_serviceRequest"),
    path("staff_requests/", views.viewallrequestsbystaff, name="staff_requests"),
    path("appled_requests/",views.appled_requests, name="appled_requests"),
    path("view_request/<int:id>/", views.view_request_detail, name="view_request_detail"),
    path("reject_request/<int:id>/", views.reject_request, name="reject_request"),
    path("upload_documents/<int:id>/", views.upload_documents, name="upload_documents"),
    path("view_request_document/<int:id>/", views.view_request_document_detail, name="view_request_document_detail"),
    path("edit_request_document/<int:id>/", views.edit_request_document, name="edit_request_document"),
    path("delete_request_document/<int:id>/", views.delete_request_document, name="delete_request_document"),
    path("view_reason/<int:id>/", views.view_reason, name="view_reason"),
    path("track_status/", views.track_application_status, name="track_status"),
    path("edit_rejected/<int:id>/", views.edit_rejected_application, name="edit_rejected_application"),
    path("admin_view_requests/", views.admin_view_requests, name="admin_view_requests"),
    path("clear_all_requests/", views.clear_all_requests, name="clear_all_requests"),
    path("delete_application/<int:id>/", views.delete_application, name="delete_application"),
]