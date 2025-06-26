from enum import Enum

class UserProfession(str, Enum):
    AUTHOR = "author"
    STUDENT = "student"
    LEARNER = "learner"
    EDUCATOR = "educator"