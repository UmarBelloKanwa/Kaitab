from fastapi import HTTPException
from sqlmodel import Session, select, func
from sqlalchemy.orm import selectinload
from app.features.auth.schemas import CurrentUser, UserCookies
from .models import Cortex, CortexSetting, CortexChatLogs, ArticleChunk, CortexUsage
from .schema import CortexSettingsUpdate, QueryInput, QueryResponse, ChatSessionSummary, ChatMessage
from .cortex_ai import generate_social_post
from ..articles.models import Article
from ..authors.models import AuthorProfile
from ..authors.service import AuthorService
from ..posts.models import AuthorPost
from app.core.database import engine
from ..authors.service import AuthorService
from .utils import get_rag_chain, tiptap_to_chunks
from .constant import DAILY_LIMIT_FREE
from typing import Optional
from datetime import datetime
from ..subscriptions.constant import SubscriptionPlanType
from ..users.models import User
import uuid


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

    def create_cortex_for_author(self, author_profile: AuthorProfile, awakened: bool = True) -> Cortex:
      # Called ONCE when user clicks "Awaken your Cortex" (or during onboarding opt-in).
      if author_profile.cortex:
          # Already has a Cortex → return it (maybe re-awaken if dormant)
          return author_profile.cortex

      cortex = Cortex(author_public_id=author_profile.public_id)
      self.session.add(cortex)
      self.session.flush()  # get cortex.id

      setting = CortexSetting(
          cortex_id=cortex.id,
          is_awakened=awakened,          # because user explicitly asked for it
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

    def article_json_to_chunks(self, author_id: uuid.UUID, article_id: int, article_json: dict):
        article_chunks = tiptap_to_chunks(article_json)
        for chunk in article_chunks:
            chunk_record = ArticleChunk(
                article_id=article_id,
                author_public_id=author_id,
                chunk_index=chunk["chunk_index"],
                text=chunk["text"],
                embedding=chunk["embedding"],
                embedding_model=chunk["embedding_model"],
                meta_data=chunk["metadata"],
            )
            self.session.add(chunk_record)
        
        self.session.commit()

    def insert_chat_logs(self, session_id, user_query, ai_response, cortex: Cortex):
        chat_log = CortexChatLogs(
            session_id=session_id,
            user_query=user_query,
            ai_response=ai_response,
            user_public_id=self.current_user.sub,
            cortex_id=cortex.id,
            
            # model=model,
        )
        self.session.add(chat_log)
        self.session.commit()
        return self.session.refresh(chat_log)
    
    def get_chat_history(self, session_id):
        statement = (
            select(CortexChatLogs)
            .where(CortexChatLogs.session_id == session_id)
            .order_by(CortexChatLogs.created_at)
        )
        results = self.session.exec(statement).all()
        messages = []
        for row in results:
            messages.extend([
                {"role": "human", "content": row.user_query},
                {"role": "ai", "content": row.ai_response}
            ])
        return messages
    
    def is_author_cortex_awakened(self, author_public_id: uuid.UUID) -> bool:
        statement = (
            select(CortexSetting)
            .join(Cortex, CortexSetting.cortex_id == Cortex.id)
            .where(Cortex.author_public_id == author_public_id)
        )
        cortex_setting = self.session.exec(statement).first()
        if cortex_setting and cortex_setting.is_awakened:
            return True
        return False
    
    def get_author_cortex(
        self,
        author_public_id: uuid.UUID
    ) -> Optional[Cortex]:

        statement = (
            select(Cortex)
            .where(Cortex.author_public_id == author_public_id)
            .options(selectinload(Cortex.setting))
        )

        return self.session.exec(statement).first()

    async def chat(self, query_input: QueryInput, author_handle: str):
        author_service = AuthorService(
            db_session=self.session,
            current_user=self.current_user,
            cookies=self.cookies,
        )

        author_profile = author_service.get_author_by_handle(author_handle)
        cortex = self.get_author_cortex(author_profile.public_id)

        if not cortex or not cortex.setting.is_awakened:
            raise HTTPException(status_code=400, detail="Author's Cortex is not awakened.")

        session_id = query_input.session_id or str(uuid.uuid4())

        usage = self.fetch_usage_record(cortex=cortex)
        usage = self.reset_if_needed(usage=usage)

        if usage.plan == SubscriptionPlanType.free:
            daily_limit = DAILY_LIMIT_FREE
            #monthly_tokens_limit = MONTHLY_TOKENS_FREE
        # else:
        #     daily_limit = DAILY_LIMIT_PRO
        #     monthly_tokens_limit = MONTHLY_TOKENS_PRO

        if usage.messages_today >= daily_limit:
            raise HTTPException(
                status_code=429,
                detail=f"You have reached your daily chat limit of {daily_limit} messages."
            )
        chat_history = self.get_chat_history(session_id)

        user = self.session.exec(select(User).where(User.public_id == self.current_user.sub)).first()
        
        rag_chain = get_rag_chain(
            author_id=author_profile.public_id, 
            author=author_profile,
            user_name=user.full_name,
            chat_history=chat_history,
            user_input=query_input.question,
        )
        answer = rag_chain
        self.insert_chat_logs(
            session_id=session_id, 
            user_query=query_input.question, 
            ai_response=answer,
            cortex=cortex
        )
        return QueryResponse(answer=answer, session_id=session_id)
    
    def get_all_user_sessions_with_summary(self, author_handle: str):
        stmt = (
            select(
                CortexChatLogs.session_id,
                CortexChatLogs.user_query,
                CortexChatLogs.created_at,
                func.row_number()
                .over(
                    partition_by=CortexChatLogs.session_id,
                    order_by=CortexChatLogs.created_at.desc()
                )
                .label("row_num")
            )
            .join(Cortex, CortexChatLogs.cortex_id == Cortex.id)
            .join(AuthorProfile, Cortex.author_public_id == AuthorProfile.public_id)
            .where(
                CortexChatLogs.user_public_id == self.current_user.sub,
                AuthorProfile.handle == author_handle
            )
            .subquery()
        )

        # select only row_num == 1
        final_stmt = select(
            stmt.c.session_id,
            stmt.c.user_query,
            stmt.c.created_at
        ).where(stmt.c.row_num == 1)

        result = self.session.exec(final_stmt).all()

        return [
            ChatSessionSummary(
                session_id=session_id,
                last_message=user_query,
                last_updated=created_at
            )
            for session_id, user_query, created_at in result
        ]

    def get_session_history(self, session_id: uuid.UUID):
        """
        Returns all messages in a session in order.
        """
        stmt = (
            select(CortexChatLogs)
            .where(CortexChatLogs.session_id == session_id)
            .order_by(CortexChatLogs.created_at.asc())
        )
        logs = self.session.exec(stmt).all()

        messages: list[ChatMessage] = []

        for log in logs:
            messages.append(
                ChatMessage(
                    role="user",
                    content=log.user_query,
                    created_at=datetime.fromisoformat(log.created_at),
                )
            )
            messages.append(
                ChatMessage(
                    role="cortex",
                    content=log.ai_response,
                    created_at=datetime.fromisoformat(log.created_at),
                )
            )
        
        return messages
    

    def reset_if_needed(self, usage: CortexUsage):
        now = datetime.utcnow()

        # Daily reset
        if usage.last_daily_reset.date() != now.date():
            usage.messages_today = 0
            usage.last_daily_reset = now

        # Monthly reset
        # if usage.last_monthly_reset.month != now.month:
        #     usage.tokens_used_month = 0
        #     usage.last_monthly_reset = now
        
        self.session.add(usage)
        self.session.commit()
        self.session.refresh(usage)
        return usage
    
    def fetch_usage_record(self, cortex: Cortex):
        usage = self.session.exec(
            select(CortexUsage)
            .where(
                CortexUsage.cortex_id == cortex.id,
                CortexUsage.user_id == self.current_user.sub
            )
        ).first()

        if not usage:
            usage = CortexUsage(
                user_id=self.current_user.sub,
                cortex_id=cortex.id
            )
            self.session.add(usage)
            self.session.commit()
            self.session.refresh(usage)
        
        return usage
