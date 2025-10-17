from enum import Enum

class UserProfession(str, Enum):
    AUTHOR = "author"
    STUDENT = "student"
    LEARNER = "learner"
    EDUCATOR = "educator"

professions_data = ["author", "student", "learner", "educator"]

class UserBuckets(str, Enum):
    PRIVATE_ASSETS = "private-assets"
    PUBLIC_ASSETS = "private-assets"

