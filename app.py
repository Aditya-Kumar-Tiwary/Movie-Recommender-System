
import pickle
from pathlib import Path

import requests
import streamlit as st
import pandas as pd


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CineMatch | Movie Recommender",
    page_icon="🎬",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent


# --------------------------------------------------
# CUSTOM CINEMATIC DESIGN
# --------------------------------------------------

st.markdown("""

<style>
    .stApp {
    background: #080808;
    color: #ffffff;
}

section[data-testid="stMain"] {
    background: transparent;
    position: relative;
    z-index: 1;
}

    h1, h2, h3, p, label {
        color: #ffffff;
    }

    .hero {
        text-align: center;
        padding: 45px 10px 35px 10px;
    }

    .hero h1 {
        font-size: 52px;
        font-weight: 900;
        letter-spacing: 2px;
        color: #ffffff;
        text-shadow: 0 0 25px rgba(229, 9, 20, 0.35);
    }

    .hero p {
        color: #b3b3b3;
        font-size: 17px;
    }

    .movie-card {
        background: #191919;
        padding: 15px;
        border-radius: 14px;
        min-height: 145px;
        border: 1px solid #333333;
    }

    .movie-title {
        font-size: 17px;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 8px;
    }

    .movie-info {
        color: #b3b3b3;
        font-size: 13px;
        margin-bottom: 8px;
    }

    .movie-overview {
        color: #b3b3b3;
        font-size: 13px;
        line-height: 1.5;
    }

    .stButton > button {
        background: linear-gradient(90deg, #e50914, #b20710);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 25px;
        font-weight: bold;
        width: 100%;
        transition: 0.3s ease;
    }

    .stButton > button:hover {
        background: #ff1b2d;
        color: white;
        transform: translateY(-2px);
    }

    section[data-testid="stSidebar"] {
        background: #111111;
    }

    div[data-baseweb="select"] > div {
        background-color: #191919;
        border-color: #444444;
        color: white;
    }

    hr {
        border-color: #333333;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD MOVIE DATA
# --------------------------------------------------

@st.cache_data
def load_movie_data():
    with open(BASE_DIR / "movie_dict.pkl", "rb") as file:
        movie_dictionary = pickle.load(file)

    with open(BASE_DIR / "similarity.pkl", "rb") as file:
        similarity_matrix = pickle.load(file)

    movie_dataframe = pd.DataFrame(movie_dictionary)

    return movie_dataframe, similarity_matrix


try:
    movies, similarity = load_movie_data()
except Exception as error:
    st.error("Unable to load movie database.")
    st.exception(error)
    st.stop()


# --------------------------------------------------
# FETCH MOVIE DETAILS FROM TMDB
# --------------------------------------------------

@st.cache_data(ttl=3600)
def fetch_movie_details(movie_id):

    try:
        api_key = st.secrets["TMDB_API_KEY"]

        url = f"https://api.themoviedb.org/3/movie/{movie_id}"

        response = requests.get(
            url,
            params={
                "api_key": api_key,
                "language": "en-US"
            },
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        poster_path = data.get("poster_path")

        poster_url = None

        if poster_path:
            poster_url = (
                "https://image.tmdb.org/t/p/w500"
                + poster_path
            )

        return {
    "poster": poster_url,
    "backdrop": (
        "https://image.tmdb.org/t/p/w1280" + data["backdrop_path"]
        if data.get("backdrop_path")
        else None
    ),
    "rating": data.get("vote_average"),
    "release_date": data.get("release_date"),
    "overview": data.get("overview"),
    "genres": [genre["name"] for genre in data.get("genres", [])]
}

    except Exception:
        return None


# --------------------------------------------------
# MOVIE RECOMMENDATION FUNCTION
# --------------------------------------------------

def recommend(movie_name):

    movie_index = movies[
        movies["title"] == movie_name
    ].index[0]

    distances = similarity[movie_index]

    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommendations = []

    for item in movie_list:

        index = item[0]

        movie_id = movies.iloc[index]["movie_id"]
        movie_title = movies.iloc[index]["title"]

        details = fetch_movie_details(movie_id)

        recommendations.append({
            "title": movie_title,
            "details": details
        })

    return recommendations


# --------------------------------------------------
# CINEMATIC POSTER WALL
# --------------------------------------------------

@st.cache_data(ttl=3600)
def get_background_posters():

    poster_urls = []

    for movie_id in movies["movie_id"].drop_duplicates().head(40):

        details = fetch_movie_details(movie_id)

        if details and details["poster"]:
            poster_urls.append(details["poster"])

    return poster_urls


background_posters = get_background_posters()

if background_posters:

    poster_images = "".join(
        f'<img src="{url}" />'
        for url in background_posters
    )

    st.markdown(
        f"""
        <style>
            .poster-wall {{
                position: fixed;
                inset: 0;
                z-index: 0;
                display: grid;
                grid-template-columns: repeat(8, 1fr);
                gap: 10px;
                padding: 10px;
                overflow: hidden;
                opacity: 0.85;
                pointer-events: none;
            }}

            .poster-wall img {{
                width: 100%;
                height: 270px;
                object-fit: cover;
                border-radius: 8px;
                filter: saturate(0.8);
            }}

            .poster-wall::after {{
                content: "";
                position: absolute;
                inset: 0;
                background: linear-gradient(
                    to bottom,
                    rgba(0,0,0,0.55),
                    rgba(0,0,0,0.80)
                );
            }}
        </style>

        <div class="poster-wall">
            {poster_images}
        </div>
        """,
        unsafe_allow_html=True
    )

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>🎬 CineMatch</h1>
    <p>Discover your next favourite movie with intelligent recommendations.</p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# MOVIE SEARCH SECTION
# --------------------------------------------------

st.markdown("### 🔍 Find Your Next Movie")

selected_movie = st.selectbox(
    "Search or select a movie",
    movies["title"].values
)

if st.button("✨ Show Recommendations"):

    with st.spinner("Finding movies you might love..."):

        st.session_state["recommendations"] = recommend(
            selected_movie
        )

        st.session_state["selected_movie"] = selected_movie



# --------------------------------------------------
# FEATURED MOVIE SECTION
# --------------------------------------------------

if "selected_movie" in st.session_state:

    selected_movie = st.session_state["selected_movie"]

    selected_movie_id = movies.loc[
        movies["title"] == selected_movie,
        "movie_id"
    ].iloc[0]

    featured_details = fetch_movie_details(selected_movie_id)

    if featured_details:

        st.markdown("## 🔥 Featured Movie")

        backdrop = featured_details["backdrop"]

        if backdrop:

            st.markdown(
                f"""
                <div style="
                    background-image:
                    linear-gradient(
                        to right,
                        rgba(0,0,0,0.95),
                        rgba(0,0,0,0.45)
                    ),
                    url('{backdrop}');
                    background-size: cover;
                    background-position: center;
                    padding: 45px 35px;
                    border-radius: 16px;
                    min-height: 260px;
                    display: flex;
                    flex-direction: column;
                    justify-content: center;
                    border: 1px solid #333;
                ">
                    <h1 style="
                        font-size: 36px;
                        font-weight: 900;
                        color: white;
                    ">
                        {selected_movie}
                    </h1>
                    <p style="
                        color: #eeeeee;
                        max-width: 650px;
                        font-size: 15px;
                    ">
                        {featured_details["overview"] or "Discover this movie."}
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

        else:
            st.markdown(f"### {selected_movie}")
            st.caption("Featured movie backdrop unavailable")

        # Movie information
        info1, info2, info3 = st.columns(3)

        with info1:
            rating = featured_details["rating"]
            if rating is not None:
                st.metric("⭐ TMDB Rating", f"{rating:.1f}/10")

        with info2:
            release_date = featured_details["release_date"]
            if release_date:
                st.metric("📅 Release Year", release_date[:4])

        with info3:
            genres = featured_details["genres"]
            if genres:
                st.markdown("**🎭 Genres**")
                st.write(", ".join(genres))


# --------------------------------------------------
# DISPLAY RECOMMENDATIONS
# --------------------------------------------------

if "recommendations" in st.session_state:

    st.divider()

    st.markdown(
        f"## 🍿 Movies Similar to {st.session_state['selected_movie']}"
    )

    recommendations = st.session_state["recommendations"]

    if "explore_movie" not in st.session_state:
        st.session_state["explore_movie"] = None

    columns = st.columns(5, gap="medium")

    for index, column in enumerate(columns):

        movie = recommendations[index]
        details = movie["details"]

        with column:

            # Movie Poster
            if details and details["poster"]:

                st.image(
                    details["poster"],
                    use_container_width=True
                )

            else:
                st.markdown(
                    """
                    <div style="
                        height: 260px;
                        background: #191919;
                        border: 1px solid #333;
                        border-radius: 12px;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        color: #999;
                    ">
                        🎞️ Poster unavailable
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            # Movie Title
            st.markdown(
                f"""
                <div style="
                    font-size: 17px;
                    font-weight: 700;
                    color: white;
                    margin-top: 12px;
                    min-height: 48px;
                ">
                    {movie["title"]}
                </div>
                """,
                unsafe_allow_html=True
            )

            # Movie Rating and Release Year
            if details:

                rating = details["rating"]
                release_date = details["release_date"]

                if rating is not None:
                    st.markdown(f"⭐ **{rating:.1f}/10**")

                if release_date:
                    st.caption(f"📅 {release_date[:4]}")

                               # Movie Overview
                if details["overview"]:

                    with st.expander("View Details"):
                        st.write(details["overview"])

                # Explore Movie Button
                if st.button("Explore Movie", key=f"explore_{index}"):

                    st.session_state["explore_movie"] = movie["title"]

            else:
                st.caption("Movie details unavailable")

# --------------------------------------------------
# EXPLORE MOVIE DETAILS
# --------------------------------------------------

if "explore_movie" not in st.session_state:
    st.session_state["explore_movie"] = None

if st.session_state["explore_movie"]:

    selected_title = st.session_state["explore_movie"]

    selected_movie = movies[
        movies["title"] == selected_title
    ].iloc[0]

    movie_id = selected_movie["movie_id"]

    movie_details = fetch_movie_details(movie_id)

    st.divider()

    st.markdown("## 🎬 Explore Movie")

    if movie_details:

        if movie_details["backdrop"]:
            st.image(
                movie_details["backdrop"],
                use_container_width=True
            )

        st.markdown(f"### {selected_title}")

        if movie_details["rating"] is not None:
            st.write(f"⭐ Rating: {movie_details['rating']:.1f}/10")

        if movie_details["release_date"]:
            st.write(f"📅 Release Date: {movie_details['release_date']}")

        if movie_details["genres"]:
            st.write("🎭 Genres: " + ", ".join(movie_details["genres"]))

        st.markdown("### Overview")

        st.write(
            movie_details["overview"] or "Overview unavailable."
        )

    else:
        st.warning("Movie details are currently unavailable.")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#8793a8; padding:15px;">
        Powered by Python, Streamlit and TMDB
        <br>
        Made with ❤️ for movie lovers
    </div>
    """,
    unsafe_allow_html=True
)
