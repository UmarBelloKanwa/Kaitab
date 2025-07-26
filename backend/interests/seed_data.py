from sqlmodel import Session, select
from .models import Interest, Category
from ..dependencies import get_session
import os
import json
import os

seed_data_path = os.path.join(os.path.dirname(__file__), "seed_data.json")
with open(seed_data_path, "r") as f:
    categories_data = json.load(f)


def seed_categories_and_interests():
    session_generator = get_session()
    session = next(session_generator)

    try:
        for category_name, interest_list in categories_data.items():
            # Check if category exists
            category = session.exec(
                select(Category).where(Category.name == category_name)
            ).first()
            if not category:
                category = Category(name=category_name)
                session.add(category)
                session.commit()
                session.refresh(category)

            for interest_name in interest_list:
                statement = select(Interest).where(
                    Interest.name == interest_name, Interest.category_id == category.id
                )
                exists = session.exec(statement).first()
                if not exists:
                    interest = Interest(name=interest_name, category_id=category.id)
                    session.add(interest)

            session.commit()
    finally:
        session.close()
