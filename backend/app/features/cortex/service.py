from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from app.features.auth.schemas import CurrentUser, UserCookies
from .models import Cortex, CortexSetting
from .schema import CortexSettingsUpdate
from .cortex_ai import generate_social_post
from random import sample, shuffle
from ..books.models import Book
from ..authors.models import AuthorProfile
from ..posts.models import AuthorPost
from app.core.database import engine
from ..authors.service import AuthorService


class CortexService:
    def __init__(
        self,
        db_session: Session,
        current_user: CurrentUser | None,
        cookies: UserCookies,
    ):
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies
    
    def create_cortex_for_author(self, author_profile: AuthorProfile) -> Cortex:
      # Called ONCE when user clicks "Awaken your Cortex" (or during onboarding opt-in).
      if author_profile.cortex:
          # Already has a Cortex → return it (maybe re-awaken if dormant)
          return author_profile.cortex

      cortex = Cortex(author_public_id=author_profile.public_id)
      self.session.add(cortex)
      self.session.flush()  # get cortex.id

      setting = CortexSetting(
          cortex_id=cortex.id,
          is_awakened=True,           # because user explicitly asked for it
      )
      self.session.add(setting)

      self.session.commit()
      self.session.refresh(author_profile)

      print(f"Cortex awakened for {author_profile.name} (@{author_profile.handle})")
      return cortex
    
    @staticmethod
    def create_daily_posts_based_on_books():
      print("Starting daily Cortex-powered post generation")

      with Session(engine) as session:
          # 1. Get only books whose author has an ACTIVE & ALLOWED Cortex
          books = session.exec(
              select(Book)
              .join(AuthorProfile, Book.author_public_id == AuthorProfile.public_id)
              .join(Cortex, Cortex.author_public_id == AuthorProfile.public_id)
              .join(CortexSetting, CortexSetting.cortex_id == Cortex.id)
              .where(CortexSetting.is_awakened == True)
              .where(CortexSetting.auto_post_enabled == True)
          ).all()

          if not books:
              print("No authors have enabled Cortex auto-posting today.")
              return

          for book in books:
              author = book.author
              cortex = author.cortex
              print(f"Generating post for {author.name}'s Cortex (@{author.handle}) – Book: {book.name}")

              chapters = list(book.chapters)
              if not chapters:
                  print("  → No chapters, skipping")
                  continue

              # Use up to 3 random chapters
              chapters_to_use = sample(chapters, k=min(3, len(chapters)))
              shuffle(chapters_to_use)

              combined_content = ""
              combined_title = ""
              for ch in chapters_to_use:
                  combined_content += f"{ch.title}:\n{ch.content}\n\n"
                  combined_title += f"{ch.title} "

              content = generate_social_post(
                  chapter_content={"book_content": combined_content},
                  book_name=book.name,
                  chapter_title=combined_title.strip(),
                  author_name=author.name,
                  cortex_mode=True  # optional flag so your prompt knows it's from Cortex
              )

              if not content:
                  print("  → Generation failed or returned empty")
                  continue

              post = AuthorPost(
                  book_public_id=book.public_id,
                  author_id=author.id,
                  is_book_post=True,
                  is_human=False,           # this post is from Cortex
                  content=content,
                  # cortex_post=True,         # new flag — highly recommended!
                  cortex_id=cortex.id,      # link directly to which Cortex made it
              )
              session.add(post)

          session.commit()
          print("Daily Cortex posts generation completed.")
    
    def get_current_cortex(self) -> Cortex | None:
        select_cortex = (
            select(Cortex)
            .join(Cortex.author)   # explicit join
            .where(AuthorProfile.user_public_id == self.current_user.sub)
            .options(selectinload(Cortex.setting))  
        )
        cortex = self.session.exec(select_cortex).first()
        return cortex

    async def update_cortex_settings(self, settings_data: CortexSettingsUpdate):
      
      cortex = self.get_current_cortex()

      if settings_data.is_awakened and not cortex:
          author_service = AuthorService(
              db_session=self.session,
              current_user=self.current_user,
              cookies=self.cookies,
          )
          author_profile = await author_service.get_current_author()
          cortex = self.create_cortex_for_author(author_profile)
      
      if not cortex:
        raise ValueError("Cortex not found and not being awakened.")

      if cortex.setting is None:
          cortex.setting = CortexSetting(cortex_id=cortex.id)
          self.session.add(cortex.setting)

      cortex.setting.is_awakened = settings_data.is_awakened
      cortex.setting.auto_post_enabled = settings_data.auto_post_enabled

      # Safety rule: cannot have auto_post_enabled=True if not awakened
      if cortex.setting.is_awakened is False:
          cortex.setting.auto_post_enabled = False
          
      # Commit
      self.session.add(cortex.setting)
      self.session.commit()
      self.session.refresh(cortex)  

      return cortex.model_dump(
        exclude={"id", "setting.cortex_id"},
        by_alias=True,
    )
