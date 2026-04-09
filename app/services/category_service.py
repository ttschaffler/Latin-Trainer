from sqlalchemy.orm import Session

from app.models import Category
from app.schemas import CategoryCreate, CategoryUpdate

DEFAULT_CATEGORIES = [
    {"name": "Food & Dining", "description": "Restaurants, groceries, coffee shops", "color": "#EF4444"},
    {"name": "Transportation", "description": "Gas, public transit, rideshares, parking", "color": "#F59E0B"},
    {"name": "Shopping", "description": "Retail, online shopping, clothing", "color": "#8B5CF6"},
    {"name": "Entertainment", "description": "Movies, games, subscriptions, hobbies", "color": "#EC4899"},
    {"name": "Bills & Utilities", "description": "Rent, electricity, water, internet, phone", "color": "#6366F1"},
    {"name": "Health", "description": "Medical, pharmacy, gym, wellness", "color": "#10B981"},
    {"name": "Travel", "description": "Flights, hotels, vacation expenses", "color": "#06B6D4"},
    {"name": "Education", "description": "Courses, books, tuition, supplies", "color": "#F97316"},
    {"name": "Personal", "description": "Haircuts, gifts, personal care", "color": "#14B8A6"},
    {"name": "Other", "description": "Miscellaneous expenses", "color": "#6B7280"},
]


def seed_default_categories(db: Session) -> None:
    """Create default categories if none exist."""
    if db.query(Category).count() > 0:
        return
    for cat_data in DEFAULT_CATEGORIES:
        db.add(Category(**cat_data))
    db.commit()


def create_category(db: Session, category_data: CategoryCreate) -> Category:
    category = Category(**category_data.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def get_category(db: Session, category_id: int) -> Category | None:
    return db.query(Category).filter(Category.id == category_id).first()


def get_categories(db: Session) -> list[Category]:
    return db.query(Category).order_by(Category.name).all()


def update_category(
    db: Session, category_id: int, category_data: CategoryUpdate
) -> Category | None:
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        return None

    update_data = category_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(category, field, value)

    db.commit()
    db.refresh(category)
    return category


def delete_category(db: Session, category_id: int) -> bool:
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        return False
    db.delete(category)
    db.commit()
    return True
