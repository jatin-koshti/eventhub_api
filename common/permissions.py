from rest_framework import permissions


class IsOrganizerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow read-only access for any request,
    but write access only to organizers or admins.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(
            request.user and 
            request.user.is_authenticated and 
            (request.user.role in ['ORGANIZER', 'ADMIN'] or request.user.is_staff)
        )


class IsEventOwnerOrAdmin(permissions.BasePermission):
    """
    Custom permission to allow only the organizer of the event or admin to edit/delete it.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(
            request.user and 
            request.user.is_authenticated and 
            (obj.organizer == request.user or request.user.is_staff or request.user.role == 'ADMIN')
        )


class IsTicketOwnerOrAdmin(permissions.BasePermission):
    """
    Custom permission to allow registration viewing/cancelling only by the ticket holder,
    the event organizer, or an admin.
    """
    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        return bool(
            obj.user == request.user or
            obj.event.organizer == request.user or
            request.user.is_staff or
            request.user.role == 'ADMIN'
        )
