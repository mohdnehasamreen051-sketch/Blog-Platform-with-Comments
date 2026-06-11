import streamlit as st
import sqlite3
import pandas as pd

# Database Connection
conn = sqlite3.connect(
    "blog.db",
    check_same_thread=False
)

cursor = conn.cursor()

st.set_page_config(
    page_title="Blog Platform",
    layout="wide"
)

# Session Variables
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

# -------------------
# REGISTER
# -------------------

def register():

    st.title("User Registration")

    username = st.text_input(
        "Username"
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Register"):

        try:

            cursor.execute(
                """
                INSERT INTO users
                (username,password)
                VALUES(?,?)
                """,
                (username,password)
            )

            conn.commit()

            st.success(
                "Registration Successful"
            )

        except:
            st.error(
                "Username Already Exists"
            )

# -------------------
# LOGIN
# -------------------

def login():

    st.title("Login")

    username = st.text_input(
        "Username"
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        cursor.execute(
            """
            SELECT * FROM users
            WHERE username=? AND password=?
            """,
            (username,password)
        )

        user = cursor.fetchone()

        if user:

            st.session_state.logged_in = True
            st.session_state.username = username

            st.success(
                "Login Successful"
            )

            st.rerun()

        else:
            st.error(
                "Invalid Credentials"
            )

# -------------------
# DASHBOARD
# -------------------

def dashboard():

    st.title("Blog Platform")

    st.write(
        f"Welcome {st.session_state.username}"
    )

    menu = st.sidebar.radio(
        "Menu",
        [
            "Create Post",
            "View Posts",
            "My Posts"
        ]
    )

    # CREATE POST

    if menu == "Create Post":

        st.header("Create New Blog")

        title = st.text_input(
            "Blog Title"
        )

        content = st.text_area(
            "Blog Content"
        )

        if st.button(
            "Publish"
        ):

            cursor.execute(
                """
                INSERT INTO posts
                (title,content,author)
                VALUES(?,?,?)
                """,
                (
                    title,
                    content,
                    st.session_state.username
                )
            )

            conn.commit()

            st.success(
                "Blog Published"
            )

    # VIEW POSTS

    elif menu == "View Posts":

        st.header("All Blogs")

        cursor.execute(
            """
            SELECT * FROM posts
            ORDER BY id DESC
            """
        )

        posts = cursor.fetchall()

        for post in posts:

            st.markdown("---")

            st.subheader(post[1])

            st.write(post[2])

            st.caption(
                f"Author: {post[3]}"
            )

            st.write("Comments")

            comments = cursor.execute(
                """
                SELECT * FROM comments
                WHERE post_id=?
                """,
                (post[0],)
            ).fetchall()

            for comment in comments:

                st.write(
                    f"💬 {comment[2]} : {comment[3]}"
                )

            new_comment = st.text_input(
                "Add Comment",
                key=f"comment{post[0]}"
            )

            if st.button(
                "Post Comment",
                key=f"btn{post[0]}"
            ):

                cursor.execute(
                    """
                    INSERT INTO comments
                    (
                    post_id,
                    username,
                    comment
                    )
                    VALUES(?,?,?)
                    """,
                    (
                        post[0],
                        st.session_state.username,
                        new_comment
                    )
                )

                conn.commit()

                st.success(
                    "Comment Added"
                )

                st.rerun()

    # MY POSTS

    elif menu == "My Posts":

        st.header("My Blogs")

        cursor.execute(
            """
            SELECT * FROM posts
            WHERE author=?
            """,
            (
                st.session_state.username,
            )
        )

        posts = cursor.fetchall()

        for post in posts:

            st.markdown("---")

            st.subheader(post[1])

            st.write(post[2])

            new_title = st.text_input(
                "Edit Title",
                value=post[1],
                key=f"title{post[0]}"
            )

            new_content = st.text_area(
                "Edit Content",
                value=post[2],
                key=f"content{post[0]}"
            )

            col1,col2 = st.columns(2)

            with col1:

                if st.button(
                    "Update",
                    key=f"update{post[0]}"
                ):

                    cursor.execute(
                        """
                        UPDATE posts
                        SET title=?,
                            content=?
                        WHERE id=?
                        """,
                        (
                            new_title,
                            new_content,
                            post[0]
                        )
                    )

                    conn.commit()

                    st.success(
                        "Updated"
                    )

                    st.rerun()

            with col2:

                if st.button(
                    "Delete",
                    key=f"delete{post[0]}"
                ):

                    cursor.execute(
                        """
                        DELETE FROM posts
                        WHERE id=?
                        """,
                        (post[0],)
                    )

                    conn.commit()

                    st.success(
                        "Deleted"
                    )

                    st.rerun()

# -------------------
# MAIN
# -------------------

if not st.session_state.logged_in:

    option = st.sidebar.selectbox(
        "Choose",
        [
            "Login",
            "Register"
        ]
    )

    if option == "Login":
        login()

    else:
        register()

else:

    if st.sidebar.button("Logout"):

        st.session_state.logged_in = False

        st.session_state.username = ""

        st.rerun()

    dashboard()