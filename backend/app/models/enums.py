import enum


class UserRole(str, enum.Enum):
    admin = "admin"
    manager = "manager"


class CreatorStatus(str, enum.Enum):
    pending = "pending"
    active = "active"
    blocked = "blocked"


class VideoStatus(str, enum.Enum):
    pending_moderation = "pending_moderation"
    approved = "approved"
    rejected = "rejected"
    archived = "archived"


class ViewUpdateStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class ViewSource(str, enum.Enum):
    manual = "manual"
    auto = "auto"
