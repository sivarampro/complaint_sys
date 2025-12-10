from rest_framework import viewsets, permissions, exceptions
from django.core.mail import send_mail
from django.conf import settings
from .models import Complaint
from .serializers import ComplaintSerializer, ComplaintAdminSerializer

class ComplaintViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.user.role == 'admin':
            return ComplaintAdminSerializer
        return ComplaintSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Complaint.objects.all().order_by('-created_at')
        return Complaint.objects.filter(user=user).order_by('-created_at')

    def perform_create(self, serializer):
        complaint = serializer.save(user=self.request.user)
        
        # Send email to admin
        subject = f"New Complaint Received: {complaint.title}"
        message = f"""
        A new complaint has been submitted.
        
        Title: {complaint.title}
        User: {complaint.user.username}
        Description: {complaint.description}
        
        Please log in to the admin panel to review.
        """
        
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [settings.ADMIN_EMAIL],
                fail_silently=False,
            )
        except Exception as e:
            # Log the error but don't fail the request
            print(f"Failed to send email: {e}")

    def perform_update(self, serializer):
        user = self.request.user
        if user.role != 'admin':
            # Users can only update if status is pending
            instance = self.get_object()
            if instance.status != 'pending':
                raise exceptions.PermissionDenied("You cannot edit a complaint that is being processed.")
            # Users cannot change status (handled by serializer read_only_fields, but double check)
        serializer.save()
