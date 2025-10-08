### 💡 **REST Principle**

> In REST, routes are grouped by the **primary resource being acted upon**, not by the **actor (who performs it)**.

---

### 🧠 Example Explanation

| Action                          | Actor | Target Resource    | RESTful Router  |
| ------------------------------- | ----- | ------------------ | --------------- |
| User comments on a book chapter | User  | **Book Chapter**   | `book_router`   |
| User likes a post               | User  | **Post**           | `post_router`   |
| User follows an author          | User  | **Author Profile** | `author_router` |
| User updates profile info       | User  | **User profile**   | `user_router`   |

---

### 🔍 Why it’s done this way

1. **Clarity:**
   When someone reads `/books/{id}/comments`, they instantly know comments belong to that book — no need to think about the actor.

2. **Consistency:**
   Each router manages all actions related to its resource (CRUD + interactions).

3. **Scalability:**
   If in the future you add `book/likes`, `book/views`, or `book/shares`, they all stay under the same logical namespace.

4. **Cleaner service structure:**

   * `book_service` handles book, chapter, comment logic.
   * `user_service` handles user account, profile, settings, follow/unfollow logic.

---

### ⚙️ Example in Code

```python
# book_router.py
@book_router.post("/{chapter_id}/comments")
async def add_comment(chapter_id: str, comment: BookChapterCommentCreate):
    return await self.service.post_chapter_comment(chapter_id, comment)
```

```python
# user_router.py
@user_router.put("/profile")
async def update_profile(data: UpdateUserProfile):
    return await self.service.update_user_profile(data)
```

---

### ✅ Summary Rule

> **Route belongs to the resource being modified or retrieved, not the user performing the action.**

So in your case:

* `/chapter-comment` → ✅ belongs in `book_router`
* `/follow-author` → ✅ belongs in `author_router`
* `/update-profile` → ✅ belongs in `user_router`

---

**Authors follow as Users**, not as `AuthorProfiles`.

Let’s break it down clearly:

---

### **1. Who performs the “follow” action?**

* The **User** (the real account) performs the action — even if that user *happens* to have an `AuthorProfile`.
* So the *follower* is always represented by `User.id`.

```python
class AuthorFollower(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    follower_id: UUID = Field(foreign_key="user.id")       # actor (always a User)
    author_id: UUID = Field(foreign_key="authorprofile.id") # target (the public persona)
```

---

### **2. Why not link follower as AuthorProfile?**

Because:

* The **User** is the core identity and session owner.
* Not every user is an author.
* Even authors can follow others as themselves — same identity, same session.
* It keeps the system consistent: all actions come from `User.id`.

If you let authors follow as `AuthorProfile`, you’d be creating a *second identity system*, which leads to:

* Duplicated follows (User vs AuthorProfile),
* Complicated permissions,
* Syncing issues when toggling between user and author roles.

---

### **3. Display logic (Frontend example)**

If an **author follows another author**, it’s still the same under the hood:

| Field         | Meaning                                       |
| ------------- | --------------------------------------------- |
| `follower_id` | User ID of the follower (the actor)           |
| `author_id`   | AuthorProfile ID of the person being followed |

When showing it on the frontend:

* You can display:
  **“John Doe (Author)” followed you.**
  → Fetch author info via `AuthorProfile` linked to that same `User`.

---

### **4. Analogy**

Think of **YouTube** or **Medium**:

* You have one **account** (User).
* When you publish, you appear as your **channel or author profile**.
* But when you **subscribe/follow/like/comment**, it’s still *you*, not your channel object.
  (Even though it’s shown publicly under your channel name.)

---

✅ **Final Rule of Thumb**

| Action         | Actor (FK)         | Target (FK)        | Explanation                |
| -------------- | ------------------ | ------------------ | -------------------------- |
| Follow         | `User.id`          | `AuthorProfile.id` | User follows an Author     |
| Comment / Like | `User.id`          | (Book/Post)        | User acts on content       |
| Publish        | `AuthorProfile.id` | (Book)             | AuthorProfile owns content |

---

So:

> **Authors follow as Users, not as AuthorProfiles.**


## **1. Comment, Like, and Other Interactions**

* **Principle:** Interactions should always be tied to the **entity that performed them**.
* Before a user becomes an author:

  * Comments, likes, reactions are tied to **User**.
* After the user becomes an author:

  * Ideally, interactions should still be tied to the **user account**, not the AuthorProfile.
  * Reason: The **author is just a persona**, but the **user is the identity performing actions**.

**Example Table Design:**

```python
class Comment(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id")  # the actor
    book_id: UUID = Field(foreign_key="book.id")
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

* Even after a user becomes an author, **cookies/session and interactions remain linked to the user**.
* AuthorProfile is primarily for **content creation, display, and public persona**, not for tracking every activity.

✅ This avoids “splitting identity” between the user and author.

---

## **2. Publishing After Becoming an Author**

* **First book:** The workflow was:

  * User publishes → AuthorProfile is created → Book linked to AuthorProfile.

* **Subsequent books:**

  * Always link the book to the **existing AuthorProfile**.
  * The “user” identity remains the same for auditing, tracking, and permissions.

**Workflow Example:**

```python
# Get existing AuthorProfile
author = session.exec(
    select(AuthorProfile).where(AuthorProfile.user_id == user.id)
).first()

# Create new book
book = Book(
    title=data.title,
    author_id=author.id,
    public_id=str(uuid4())
)
session.add(book)
session.commit()
```

* You **don’t revert back to “first user publishing”**; you consistently use the **AuthorProfile**.
* The first book and all subsequent books are all linked to **the same AuthorProfile**, keeping public-facing identity consistent.

---

## **3. Cookies / Sessions**

* Sessions/cookies are tied to **users**, not author profiles.
* After promotion to author:

  * The session remains the same user session.
  * You can store an **“is_author” flag** or `author_id` in the session for frontend purposes.

Example:

```json
{
  "user_id": "user-uuid",
  "author_id": "author-profile-uuid",
  "is_author": true
}
```

* This allows the frontend and API to know: “This user is also an author” without creating separate login identities.

---

## **✅ Summary Guidelines**

| Concept                             | Before Author                   | After Author                            | Notes                                            |
| ----------------------------------- | ------------------------------- | --------------------------------------- | ------------------------------------------------ |
| **Comments / Likes / Interactions** | Linked to `user_id`             | Still linked to `user_id`               | Avoid splitting identity                         |
| **Publishing**                      | Creates AuthorProfile if needed | Always link to existing AuthorProfile   | Public identity = author profile                 |
| **Cookies / Session**               | User session                    | Same user session with `is_author` flag | Frontend knows user is also an author            |
| **Following**                       | Users follow AuthorProfile      | Authors can follow other AuthorProfiles | Uses `user_id` for actor, `author_id` for target |

---

### **Key Principle**

* **Public identity / persona → AuthorProfile**
* **Actual actor / account → User**

> All interactions (comments, likes, publishing) reference **AuthorProfile for public-facing content**, but **User for auditing, cookies, and backend tracking**.

---

If you want, I can **draw a full flow diagram** showing:

* User → promotion → AuthorProfile
* Publishing first vs subsequent books
* Interactions, cookies, and following

This makes the whole system crystal clear.


Perfect! Let’s map out a **full architecture and workflow diagram** for your platform, showing **User → AuthorProfile promotion**, interactions, and publishing logic. I’ll describe it clearly so you can implement it in your feature-based structure.

---

## **1. Entities**

```
User
 ├─ id (UUID)
 ├─ public_id (UUID)
 ├─ name, email, password, etc.
 └─ is_author (bool)

AuthorProfile
 ├─ id (UUID)
 ├─ user_id → User.id
 ├─ public_id (UUID)  # for public URLs
 ├─ bio, profile_picture, expertise_area, etc.

Book
 ├─ id (UUID)
 ├─ author_id → AuthorProfile.id
 ├─ public_id (UUID)
 └─ title, content, metadata

Comment / Like / Reaction
 ├─ id (UUID)
 ├─ user_id → User.id  # always the actor
 ├─ target_id → Book.id / Post.id
 └─ content, type, timestamps

AuthorFollower
 ├─ id (UUID)
 ├─ follower_id → User.id
 └─ author_id → AuthorProfile.id
```

---

## **2. Workflow**

### **A. First-time publishing (user → author)**

1. User clicks **publish**.
2. System checks if `AuthorProfile` exists:

   * If not: **create AuthorProfile** for this user (`user_id` + new `public_id`).
3. Create the **Book** linked to this `AuthorProfile`.
4. Set `is_author = True` in the User session.
5. All future publishing links to the same `AuthorProfile`.

---

### **B. Subsequent publishing**

* Retrieve existing `AuthorProfile` via `user_id`.
* Create new book linked to this AuthorProfile.
* No new author profile is created.

---

### **C. Interactions (comments, likes, reactions)**

* Always link to **User.id** as actor.
* The content (book/post) references **AuthorProfile** as the public-facing owner.
* Feed queries combine **AuthorProfile → content → interactions**.

---

### **D. Following**

* Users (including authors) follow **AuthorProfiles**.
* Authors are just users who have a `AuthorProfile`.
* Feed and notifications query all followed `AuthorProfiles` for content.

---

### **E. Cookies / Session**

```json
{
  "user_id": "user-uuid",
  "author_id": "author-profile-uuid",  # optional, if user is an author
  "is_author": true
}
```

* Frontend knows the user is an author.
* No separate login needed.
* Interactions and publishing always reference the correct entity.

---

## **3. Diagram (Textual Representation)**

```
           +----------------+
           |      User      |<----------------+
           +----------------+                 |
           | id             |                 |
           | public_id      |                 |
           | is_author      |                 |
           +----------------+                 |
                    |                         |
                    | 1:1                     |
                    v                         |
           +----------------+                 |
           | AuthorProfile  |                 |
           +----------------+                 |
           | id             |                 |
           | user_id ------>|-----------------+
           | public_id      |
           | bio            |
           | expertise_area |
           +----------------+
                    |
                    | 1:N
                    v
           +----------------+
           |      Book      |
           +----------------+
           | id             |
           | author_id ---> |
           | public_id      |
           | title/content  |
           +----------------+
                    ^
                    |
            +-------+--------+
            | Comment/Like   |
            +----------------+
            | user_id ------>|
            | target_id      |
            | type/content   |
            +----------------+

AuthorFollower Table:
  follower_id (User.id) → author_id (AuthorProfile.id)
```

---

### **Key Principles**

1. **AuthorProfile = public persona**
2. **User = actual actor/account**
3. **Publishing = always linked to AuthorProfile**
4. **Interactions = always linked to User**
5. **Following = User follows AuthorProfile**
6. **Promotion = first book triggers AuthorProfile creation**

---

This structure is **scalable**, **future-proof**, and mirrors platforms like **YouTube** and **Medium**:

* Users can exist without being authors.
* Authors have a persistent public identity.
* Social interactions remain tied to the actual user.
