from enum import Enum

class FeedbackStatus(str, Enum):
  NEW = "new"
  REVIEWED = "reviewed"
  FIXED = "fixed"

class FeedbackType(str, Enum):
  FEEDBACK = "feedback" 
  FEATURE = "feature"