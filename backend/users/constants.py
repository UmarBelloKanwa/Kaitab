from enum import Enum

class UserRole(str, Enum):
    AUTHOR = "author"
    STUDENT = "student"
    LEARNER = "learner"
    EDUCATOR = "educator"