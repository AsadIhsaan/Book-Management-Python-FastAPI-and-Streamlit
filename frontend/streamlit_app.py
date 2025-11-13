import streamlit as st
import requests
import pandas as pd

# --- Configuration ---
# This is the URL where your FastAPI backend is running.
# If you run both on your local machine, it will be this.
BACKEND_URL = "http://127.0.0.1:8000"

# --- Helper Functions (to interact with API) ---

def get_books():
    """Fetches all books from the backend API."""
    try:
        response = requests.get(f"{BACKEND_URL}/books/")
        response.raise_for_status()  # Raise an exception for bad status codes
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching books: {e}")
        return []

def add_book_to_api(title, author, year):
    """Posts a new book to the backend API."""
    book_data = {"title": title, "author": author, "published_year": year}
    try:
        response = requests.post(f"{BACKEND_URL}/books/", json=book_data)
        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        st.error(f"Error adding book: {e.json()}")
        return False

def update_book_in_api(book_id, title, author, year):
    """Puts an update for a specific book to the backend API."""
    book_data = {"title": title, "author": author, "published_year": year}
    try:
        response = requests.put(f"{BACKEND_URL}/books/{book_id}", json=book_data)
        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        st.error(f"Error updating book: {e.json()}")
        return False

def delete_book_from_api(book_id):
    """Deletes a specific book from the backend API."""
    try:
        response = requests.delete(f"{BACKEND_URL}/books/{book_id}")
        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        st.error(f"Error deleting book: {e.json()}")
        return False

# --- Streamlit App UI ---

st.set_page_config(page_title="Book Management App", layout="wide")
st.title("📚 Book Management App")
st.markdown("Manage your book collection with this Streamlit frontend and FastAPI backend.")

# --- 1. CREATE: Add a New Book (in the sidebar) ---
st.sidebar.header("Add a New Book")
with st.sidebar.form("new_book_form", clear_on_submit=True):
    new_title = st.text_input("Title", placeholder="The Lord of the Rings")
    new_author = st.text_input("Author", placeholder="J.R.R. Tolkien")
    new_year = st.number_input("Published Year", min_value=0, max_value=2050, value=1954, step=1)
    
    add_button = st.form_submit_button("Add Book")
    
    if add_button:
        if not new_title or not new_author:
            st.sidebar.error("Title and Author are required.")
        else:
            if add_book_to_api(new_title, new_author, new_year):
                st.sidebar.success("Book added successfully!")
                # We don't need to rerun, Streamlit will rerun automatically
                # after the button press and get_books() will fetch the new list.
            else:
                st.sidebar.error("Failed to add book.")

# --- 2. READ: Display All Books (in the main area) ---
st.header("Your Book Collection")

books_list = get_books()

if not books_list:
    st.warning("No books in your collection. Add one using the sidebar!")
else:
    # Convert list of dicts to a Pandas DataFrame for better display
    books_df = pd.DataFrame(books_list)
    books_df = books_df.set_index('id') # Set 'id' as the index
    st.dataframe(books_df, use_container_width=True)

    st.markdown("---") # Visual separator

    # --- 3. UPDATE & 4. DELETE (in the main area) ---
    st.header("Manage Existing Books")
    
    if not books_list:
        st.info("No books to manage.")
    else:
        # Create a dictionary of 'Title (Author)' -> id for the select box
        book_options = {f"{book['title']} (by {book['author']})": book['id'] for book in books_list}
        
        selected_book_label = st.selectbox("Select a book to update or delete", options=book_options.keys())
        
        if selected_book_label:
            selected_book_id = book_options[selected_book_label]
            
            # Find the full data for the selected book
            selected_book = next(book for book in books_list if book['id'] == selected_book_id)

            # --- UPDATE Form ---
            st.subheader(f"Update: {selected_book['title']}")
            with st.form(f"update_form_{selected_book_id}"):
                update_title = st.text_input("Title", value=selected_book['title'])
                update_author = st.text_input("Author", value=selected_book['author'])
                update_year = st.number_input("Published Year", min_value=0, max_value=2050, value=selected_book['published_year'], step=1)
                
                update_button = st.form_submit_button("Update Book")
                
                if update_button:
                    if update_book_in_api(selected_book_id, update_title, update_author, update_year):
                        st.success("Book updated successfully!")
                        st.rerun() # Rerun the app to show changes
                    else:
                        st.error("Failed to update book.")
            
            # --- DELETE Button ---
            st.subheader(f"Delete: {selected_book['title']}")
            if st.button("Delete This Book", key=f"delete_{selected_book_id}", type="primary"):
                if delete_book_from_api(selected_book_id):
                    st.success("Book deleted successfully!")
                    st.rerun() # Rerun the app to show changes
                else:
                    st.error("Failed to delete book.")

# To run this file, save it as frontend.py and run in a NEW terminal:
# streamlit run frontend.py