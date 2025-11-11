import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.neighbors import NearestNeighbors
from scipy.sparse import hstack
from .models import Movie, Cast

def get_similar_movies(movie_id, k=5):
    # جلب جميع الأفلام
    movies = Movie.objects.prefetch_related('genres').all()

    # التحقق من وجود الفيلم المطلوب
    if not movies.filter(id=movie_id).exists():
        return Movie.objects.none()

    # تجهيز البيانات
    data = []
    for movie in movies:
        actors = Cast.objects.filter(movie=movie).values_list('actor_name', flat=True)
        genres = movie.genres.values_list('name', flat=True)
        description = movie.description or ""
        data.append({
            "id": movie.id,
            "description": description,
            "actors": list(actors),
            "genres": list(genres)
        })

    df = pd.DataFrame(data)

    # تمثيل الوصف النصي
    tfidf = TfidfVectorizer(stop_words='english')
    desc_matrix = tfidf.fit_transform(df['description'])

    # تمثيل الممثلين
    actor_binarizer = MultiLabelBinarizer()
    actors_matrix = actor_binarizer.fit_transform(df['actors'])

    # تمثيل الأنواع
    genre_binarizer = MultiLabelBinarizer()
    genres_matrix = genre_binarizer.fit_transform(df['genres'])

    # إعطاء أوزان مختلفة لكل عنصر
    desc_weight = 1.0
    actor_weight = 1.5
    genre_weight = 2.0

    # دمج التمثيلات
    combined_matrix = hstack([
        desc_matrix * desc_weight,
        actors_matrix * actor_weight,
        genres_matrix * genre_weight
    ]).tocsr()

    # تطبيق KNN
    n_samples = combined_matrix.shape[0]
    n_neighbors = min(k + 1, n_samples)
    knn = NearestNeighbors(n_neighbors=n_neighbors, metric='cosine')
    knn.fit(combined_matrix)

    # تحديد موقع الفيلم المطلوب
    index = df[df['id'] == movie_id].index[0]
    distances, indices = knn.kneighbors(combined_matrix[index])

    # استخراج النتائج مع ترتيب حسب التشابه
    similar_ids = []
    for i, dist in zip(indices[0], distances[0]):
        similar_id = df.iloc[i]['id']
        if similar_id != movie_id:
            similar_ids.append((similar_id, dist))

    # ترتيب حسب أقل مسافة (أكثر تشابهًا)
    similar_ids.sort(key=lambda x: x[1])
    sorted_ids = [i[0] for i in similar_ids]

    return Movie.objects.filter(id__in=sorted_ids)
