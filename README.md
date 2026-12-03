# 🎬 Movie Recommender System

A content-based Movie Recommender System built using **Python and Streamlit**. The application recommends five similar movies based on the movie selected by the user and displays their posters using the TMDB API.

## 🚀 Features

- Select a movie from the dropdown menu.
- Get five similar movie recommendations.
- Display movie posters dynamically.
- Content-based filtering using cosine similarity.
- Precomputed similarity matrix for faster recommendations.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Pandas | Data manipulation |
| Scikit-learn | CountVectorizer and cosine similarity |
| Pickle | Data and model serialization |
| TMDB API | Movie poster retrieval |
| Requests | API communication |

## ⚙️ How It Works

1. Movie information is combined into text-based tags.
2. CountVectorizer converts the tags into numerical vectors.
3. Cosine similarity calculates how similar movies are to one another.
4. When a user selects a movie, the application retrieves its similarity scores.
5. The five most similar movies are selected, excluding the selected movie itself.
6. The TMDB API retrieves the posters of the recommended movies.

## 📁 Project Structure

```text
Movie-Recommender-System/
│
├── app.py
├── Untitled.ipynb
├── rebuild_similarity.py
│
├── movies.pkl
├── movie_dict.pkl
├── similarity.pkl
│
├── requirements.txt
├── Procfile
├── setup.sh
├── .gitattributes
└── .gitignore
```

| File | Description |
|---|---|
| `app.py` | Main Streamlit application |
| `Untitled.ipynb` | Notebook for data preprocessing and model development |
| `rebuild_similarity.py` | Script to regenerate the similarity matrix |
| `movies.pkl` | Processed movie dataset |
| `movie_dict.pkl` | Serialized movie data |
| `similarity.pkl` | Precomputed movie similarity matrix |
| `requirements.txt` | Project dependencies |

## 💻 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Aditya-Kumar-Tiwary/Movie-Recommender-System.git
```

### 2. Navigate to the project directory

```bash
cd Movie-Recommender-System
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal to use the application.

## 🗄️ Conceptual ER Diagram

The following diagram represents the logical relationship between movies and their similarity scores. The project uses Pickle files and a similarity matrix rather than a relational database.

```mermaid
erDiagram
    MOVIE ||--o{ SIMILARITY_SCORE : "source movie"
    MOVIE ||--o{ SIMILARITY_SCORE : "recommended movie"

    MOVIE {
        int movie_id
        string title
        string tags
    }

    SIMILARITY_SCORE {
        int source_movie_id
        int recommended_movie_id
        float similarity_score
    }
```

### Explanation

- **MOVIE:** Represents the movie dataset, including movie ID, title, and tags.
- **SIMILARITY_SCORE:** Represents the similarity score between two movies.
- One movie can have similarity scores with multiple other movies.
- The similarity matrix is stored in `similarity.pkl`.

## 🔄 Regenerating the Similarity Matrix

If you need to regenerate the similarity matrix, run:

```bash
python rebuild_similarity.py
```

This script uses `movies.pkl` to generate movie vectors and calculate cosine similarity.

## 🔑 TMDB API Configuration

The application uses the TMDB API to retrieve movie posters.

You need a valid TMDB API key. Keep your API key private and store it using an environment variable or Streamlit secrets instead of hardcoding it in `app.py`.

## 📦 Git LFS

The `similarity.pkl` file is large and is tracked using Git Large File Storage (LFS).

Install Git LFS before cloning the repository if you need to download the complete similarity matrix.

## 👨‍💻 Author

**Aditya Kumar Tiwary**

GitHub: [Aditya-Kumar-Tiwary](https://github.com/Aditya-Kumar-Tiwary)

Project Repository: [Movie Recommender System](https://github.com/Aditya-Kumar-Tiwary/Movie-Recommender-System)

---

⭐ If you find this project useful, consider giving the repository a star!