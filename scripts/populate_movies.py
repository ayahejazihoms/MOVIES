import requests
from mov.models import Movie, Genre  
from django.utils.text import slugify

API_KEY = 'ضع مفتاحك هنا'

def fetch_popular_movies():
    url = f'https://api.themoviedb.org/3/movie/popular?api_key={API_KEY}&language=ar&page=1'
    response = requests.get(url)
    return response.json().get('results', [])

def fetch_movie_details(tmdb_id):
    url = f'https://api.themoviedb.org/3/movie/{tmdb_id}?api_key={API_KEY}&language=ar'
    response = requests.get(url)
    return response.json()

def create_movie_from_tmdb(tmdb_data):
    title = tmdb_data.get('title')
    slug = slugify(title)
    release_year = int(tmdb_data['release_date'][:4]) if tmdb_data.get('release_date') else None
    poster_url = f"https://image.tmdb.org/t/p/w500{tmdb_data['poster_path']}" if tmdb_data.get('poster_path') else ''

    movie, created = Movie.objects.get_or_create(
        tmdb_id=tmdb_data['id'],
        defaults={
            'title': title,
            'slug': slug,
            'description': tmdb_data.get('overview', ''),
            'release_year': release_year,
            'category': 'Movie',
            'region': 'Global',
            'poster_url': poster_url,
            'video_url': '',
            'popularity_score': tmdb_data.get('popularity', 0.0),
            'runtime': tmdb_data.get('runtime'),
            'language': tmdb_data.get('original_language', 'en'),
            'is_featured': False,
            'is_kids_friendly': False,
        }
    )

    # إضافة الأنواع
    for genre_data in tmdb_data.get('genres', []):
        genre, _ = Genre.objects.get_or_create(name=genre_data['name'])
        movie.genres.add(genre)

    movie.save()
    print(f"✅ تمت إضافة: {movie.title}")

def populate_movies():
    movies = fetch_popular_movies()
    for movie in movies:
        details = fetch_movie_details(movie['id'])
        create_movie_from_tmdb(details)
