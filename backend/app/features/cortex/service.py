from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from app.features.auth.schemas import CurrentUser, UserCookies
from .models import Cortex, CortexSetting
from .schema import CortexSettingsUpdate
from .cortex_ai import generate_social_post
from random import sample, shuffle
from ..articles.models import Article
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
          is_awakened=True,          # because user explicitly asked for it
      )
      self.session.add(setting)

      self.session.commit()
      self.session.refresh(author_profile)

      print(f"Cortex awakened for {author_profile.name} (@{author_profile.handle})")
      return cortex
    
    @staticmethod
    def create_daily_posts_based_on_articles():
        print("Starting daily Cortex-powered post generation")

        with Session(engine) as session:
            # 1. Get authors whose Cortex is active and auto-post enabled
            eligible_authors = session.exec(
                select(AuthorProfile)
                .join(Cortex, Cortex.author_public_id == AuthorProfile.public_id)
                .join(CortexSetting, CortexSetting.cortex_id == Cortex.id)
                .where(CortexSetting.is_awakened == True)
                .where(CortexSetting.auto_post_enabled == True)
            ).all()

            if not eligible_authors:
                print("No authors have enabled Cortex auto-posting today.")
                return

            for author in eligible_authors:
                cortex = author.cortex
                if not cortex:
                    print(f"  → Skipping author {author.name} (no Cortex found)")
                    continue

                # 2. Get all articles for this author
                articles = session.exec(
                    select(Article).where(Article.author_public_id == author.public_id)
                ).all()

                if not articles:
                    print(f"  → No articles found for {author.name}")
                    continue

                for article in articles:
                    print(f"Generating post for {author.name}'s Cortex (@{author.handle}) – Article Title: {article.title}")

                    content = generate_social_post(
                        title=article.title.strip(),
                        content={"article_content": article.content},
                        # author_name=author.name,
                        # cortex_mode=True  # optional
                    )

                    if not content:
                        print("  → Generation failed or returned empty")
                        continue

                    # 3. Create AuthorPost
                    post = AuthorPost(
                        author_id=author.id,
                        author_public_id=author.public_id,
                        is_human=False,       # Cortex post
                        content=content,
                        cortex_id=cortex.id,  # link to Cortex
                        # add any other fields you need
                    )
                    session.add(post)

            session.commit()
            print("Daily Cortex posts generation completed.")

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
