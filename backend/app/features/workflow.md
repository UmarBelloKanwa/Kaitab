---

## 🔹 **Core Workflows Overview**

### **1. User Registration / Login**

* User signs up or logs in.
* A `User` record is created or retrieved.
* `is_author = False` by default.
* Session/cookies store:

  ```json
  {
    "user_id": "user-uuid",
    "is_author": false
  }
  ```

---

### **2. First-Time Publishing (User → Author Promotion)**

1. User clicks **Publish**.
2. System checks if user already has an `AuthorProfile`.
3. If not found:

   * Create new `AuthorProfile` linked to `user_id`.
   * Set `user.is_author = True`.
4. Create a new `Book` linked to that `AuthorProfile`.
5. Commit both to database.
6. Update session:

   ```json
   {
     "user_id": "user-uuid",
     "author_id": "author-profile-uuid",
     "is_author": true
   }
   ```

---

### **3. Subsequent Publishing (Existing Author)**

1. User clicks **Publish** again.
2. System fetches `AuthorProfile` via `user_id`.
3. Creates a new `Book` linked to the same `AuthorProfile`.
4. Keeps user session unchanged.

---

### **4. Commenting on a Book/Post**

1. User (or author) writes a comment.
2. System creates a `Comment`:

   ```python
   Comment(user_id=user.id, book_id=book.id, content="Nice work!")
   ```
3. Tied to **User** (actor), not AuthorProfile.
4. Display uses AuthorProfile info if the user is an author.

---

### **5. Liking / Reacting to Content**

1. User clicks “like” or adds a reaction.
2. System creates a `Reaction`:

   ```python
   Reaction(user_id=user.id, target_id=book.id, type="like")
   ```
3. Linked to `User.id` (actor).
4. Target belongs to `AuthorProfile` (public content owner).

---

### **6. Following an Author**

1. User (or author) clicks **Follow** on another Author.
2. System creates `AuthorFollower` record:

   ```python
   AuthorFollower(follower_id=user.id, author_id=target_author.id)
   ```
3. `follower_id` → always the User performing the action.
4. `author_id` → target AuthorProfile being followed.

---

### **7. Feed Generation**

1. System fetches all `AuthorProfiles` that the user follows.
2. Query all `Books` or posts from those `AuthorProfiles`.
3. Merge and sort by latest `created_at`.
4. Show public author data (name, profile picture) via `AuthorProfile`.

---

### **8. Session and Authentication Flow**

* All sessions/cookies are tied to **User**.
* If the user is also an author:

  * Include `is_author: true` and `author_id` in session.
* No separate login for authors.

---

### **9. Profile Display (Public Side)**

* When showing a book or post:

  * Use `AuthorProfile` for name, bio, and visuals.
* When showing activity (comments, likes):

  * Fetch the actor via `User → AuthorProfile` if they have one.

---

### **10. Author Dashboard**

* Uses `AuthorProfile.id` to fetch:

  * All books linked to the author.
  * All engagement metrics (comments, likes) on those books.
* But when interacting (liking/following/commenting), actions are done as the **User**.

---

### **11. Notifications**

* Follows, likes, and comments trigger notifications:

  * Actor = `User.id`
  * Target = `AuthorProfile.id` or `Book.id`
* Example:

  * “Umar Bello (Author)” commented on your book → backend fetched via `User → AuthorProfile`.

---

### **12. Author Demotion (Optional Edge Case)**

* If an author deletes their AuthorProfile:

  * `is_author = False` on User.
  * Books remain, but AuthorProfile may be archived or hidden.
* Session updates accordingly:

  ```json
  { "user_id": "user-uuid", "is_author": false }
  ```

---

## ✅ **Summary Table**

| Workflow           | Actor         | Target                  | Key Table               |
| ------------------ | ------------- | ----------------------- | ----------------------- |
| Register/Login     | User          | –                       | User                    |
| First Publish      | User          | AuthorProfile, Book     | AuthorProfile, Book     |
| Subsequent Publish | User          | AuthorProfile, Book     | Book                    |
| Comment            | User          | Book/Post               | Comment                 |
| Like/React         | User          | Book/Post               | Reaction                |
| Follow Author      | User          | AuthorProfile           | AuthorFollower          |
| Feed               | User          | Followed AuthorProfiles | Book/Post               |
| Session            | User          | –                       | Cookies/Session         |
| Notifications      | User          | AuthorProfile / Book    | Notification            |
| Author Dashboard   | User (Author) | Own Books               | Book, Comment, Reaction |

---