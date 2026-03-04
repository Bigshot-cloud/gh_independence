from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('animation/', views.animation_view, name='animation'),
    path('handle-response/', views.handle_response, name='handle_response'),
    path('success/', views.success, name='success'),
    path('generate-link/', views.generate_proposal_link, name='generate_link'),
    path('proposal/<uuid:unique_id>/', views.proposal_view, name='proposal_view'),
    path('handle-response/<uuid:unique_id>/', views.handle_response_uuid, name='handle_response_uuid'),
    path('track-interaction/<uuid:unique_id>/', views.track_interaction, name='track_interaction'),
    path('proposal-status/<uuid:unique_id>/', views.get_proposal_status, name='proposal_status'),
    path('send-message/<uuid:unique_id>/', views.send_message, name='send_message'),
]

