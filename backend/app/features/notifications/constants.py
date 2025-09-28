from enum import Enum

class NotificationAction(str, Enum):
    MARK_READ = "mark_read"
    MARK_ALL_AS_READ = "mark_all_as_read"
    DELETE = "delete"
    DELETE_ALL = "delete_all_notifications"
