from sqlmodel import Session, select
from ..auth.schemas import CurrentUser, UserCookies
from .schemas import BookUploadData
from .models import Book, BookText, BookElement
from ..config import IS_DEVELOPMENT
from ..database import supabase

class BookService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

    def publish_book(self, book_data: BookUploadData):
        pass
