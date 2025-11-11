import requests
from django.utils.text import slugify
from mov.models import Movie, Genre
from django.conf import settings

GENRE_MAP = {
    28: "Action", 12: "Adventure", 16: "Animation", 35: "Comedy", 80: "Crime",
    18: "Drama", 10749: "Romance", 14: "Fantasy", 27: "Horror", 53: "Thriller",
    10751: "Family", 878: "Science Fiction", 10770: "TV Movie"
}

def fetch_movies(page=1):
    url = f"https://api.themoviedb.org/3/movie/top_rated?api_key={settings.TMDB_API_KEY}&language=en-US&page={page}"
    response = requests.get(url)
    return response.json().get('results', []) if response.status_code == 200 else []

def import_movies(pages=5):
    for page in range(1, pages + 1):
        movies = fetch_movies(page)
        for data in movies:
            title = data.get('title')
            if not title:
                continue
            movie, created = Movie.objects.get_or_create(
                tmdb_id=data['id'],
                defaults={
                    'title': title,
                    'slug': slugify(title),
                    'description': data.get('overview', ''),
                    'release_year': int(data['release_date'][:4]) if data.get('release_date') else None,
                    'poster_url': f"https://image.tmdb.org/t/p/w500{data['poster_path']}" if data.get('poster_path') else '',
                    'category': 'Movie',
                    'region': 'Global',
                    'video_url': '',
                    'popularity_score': data.get('popularity', 0.0),
                    'runtime': None,
                    'language': data.get('original_language', 'en'),
                    'is_featured': False,
                    'is_kids_friendly': False,
                }
            )
            if created:
                print(f"✅ أُضيف: {title}")
            else:
                print(f"ℹ️ موجود مسبقًا: {title}")

            for genre_id in data.get('genre_ids', []):
                genre_name = GENRE_MAP.get(genre_id)
                if genre_name:
                    genre, _ = Genre.objects.get_or_create(name=genre_name)
                    movie.genres.add(genre)
