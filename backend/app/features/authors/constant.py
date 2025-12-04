from enum import Enum

class AuthorRole(str, Enum):
    CREATOR = "Creator" # artists, writers, musicians, designers, filmmakers
    BUILDER = "Builder" # entrepreneurs, engineers, developers, founders
    THINKER = "Thinker" # scientists, philosophers, researchers
    TEACHER = "Teacher" # educators, professors, mentors, explainers
    HEALER = "Healer" # doctors, therapists, coaches, spiritual guides
    LEADER = "Leader" # executives, lawyers, politicians, investors
    PERFORMER = "Performer" # musicians, actors, athletes, dancers, speakers
    STORYTELLER = "Storyteller" # podcasters, YouTubers, journalists, novelists
    WARRIOR = "Warrior" # activists, soldiers, discipline masters, rebels
    EXPLORER = "Explorer"  # adventurers, pioneers, travelers, experimenters
    GUARDIAN = "Guardian" # parents, protectors, caregivers, community builders

class SubscriptionPlan(str, Enum):
    FREE="FREE"
    PRO="PRO"
    PREMIUM="PREMIUM"