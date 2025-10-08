# from sqlmodel import select
# from app.core.dependencies import get_session
# from .constants import professions_data
# from .models import Profession


# def seed_user_professions():
#     session_generator = get_session()
#     session = next(session_generator)

#     for name in professions_data:
#         existing = session.exec(
#             select(Profession).where(Profession.name == name)
#         ).first()
#         if not existing:
#             profession = Profession(name=name)
#             session.add(profession)
#         session.commit()
