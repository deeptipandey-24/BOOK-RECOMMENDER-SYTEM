from flask import Flask, render_template, request
import pickle
import pandas as pd
import numpy as np

app = Flask(__name__)

# Load data once at startup
with open('popular.pkl', 'rb') as f:
    popular_df = pickle.load(f)

with open('pt.pkl', 'rb') as f:
    pt = pickle.load(f)

with open('books.pkl', 'rb') as f:
    books = pickle.load(f)

with open('similarity_scores.pkl', 'rb') as f:
    similarity_scores = pickle.load(f)


# -------------------- INDEX PAGE --------------------
@app.route('/')
def index():
    top_books = popular_df.head(50)
    return render_template(
        'index.html',
        book_name=list(top_books['Book-Title'].values),
        author=list(top_books['Book-Author'].values),
        image_url=list(top_books['Image-URL-M'].values),  # must match HTML
        votes=list(top_books['num_ratings'].values),
        rating=list(top_books['avg_ratings'].values)
    )


# -------------------- RECOMMEND PAGE --------------------
@app.route('/recommend')
def recommend_ui():
    # initially no books recommended
    return render_template(
        'recommend.html',
        book_name=None,
        author=None,
        image=None
    )


# -------------------- RECOMMEND BOOKS BASED ON USER INPUT --------------------
@app.route('/recommend_books', methods=['POST'])
def recommend():
    user_input = request.form.get('user_input')

    # check if the book exists in pt index
    if user_input not in pt.index:
        return render_template(
            'recommend.html',
            book_name=None,
            author=None,
            image=None
        )

    # get the index of the book in the pivot table
    index = np.where(pt.index == user_input)[0][0]

    # get top 4 similar books
    similar_items = sorted(
        list(enumerate(similarity_scores[index])),
        key=lambda x: x[1],
        reverse=True
    )[1:5]

    # prepare data to send to HTML
    book_name_list = []
    author_list = []
    image_list = []

    for i in similar_items:
        temp_df = books[books['Book-Title'] == pt.index[i[0]]].drop_duplicates('Book-Title')
        book_name_list.extend(list(temp_df['Book-Title'].values))
        author_list.extend(list(temp_df['Book-Author'].values))
        image_list.extend(list(temp_df['Image-URL-M'].values))

    return render_template(
        'recommend.html',
        book_name=book_name_list,
        author=author_list,
        image=image_list
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
