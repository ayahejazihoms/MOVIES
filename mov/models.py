from django.db import models
from django.utils.text import slugify
from django.utils import timezone
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, birth_date=None, is_guest=False):
        if not email and not is_guest:
            raise ValueError("البريد الإلكتروني مطلوب للمستخدم المسجل")
        user = self.model(
            email=self.normalize_email(email) if email else None,
            birth_date=birth_date,
            is_guest=is_guest
        )
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password):
        user = self.create_user(email=email, password=password)
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, null=True, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    is_guest = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email if self.email else "Guest User"

class Profile(models.Model):
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')]
    email = models.EmailField(null=True, blank=True)
    interests = models.ManyToManyField('Genre', related_name='interested_profiles', blank=True)
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
   
    full_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    is_group_watch_enabled = models.BooleanField(default=False)
    is_kids_profile = models.BooleanField(default=False)
    pin_code = models.CharField(max_length=4, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    def __str__(self):
        return f"{self.full_name} ({self.user})"


   

class Genre(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class Movie(models.Model):
    CATEGORY_CHOICES = [('Movie', 'Movie'), ('Series', 'Series'), ('Anime', 'Anime')]

    slug = models.SlugField(unique=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.IntegerField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    region = models.CharField(max_length=100)
    poster_url = models.URLField()
    video_url = models.URLField()
    is_featured = models.BooleanField(default=False)
    popularity_score = models.FloatField(default=0.0)
    genres = models.ManyToManyField(Genre, related_name='movies')
    saved_by = models.ManyToManyField('User', related_name='saved_movies', blank=True)
    is_kids_friendly = models.BooleanField(default=False)
    # ربط الفيلم بمصدر خارجي مثل TMDb:
    tmdb_id = models.IntegerField(null=True, blank=True, unique=True)
    # مدة العرض (runtime)
    runtime = models.IntegerField(null=True, blank=True)  
    language = models.CharField(max_length=50, default='en')






    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class Cast(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    actor_name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.actor_name} as {self.role}"

class RelatedMovie(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='base_movie')
    related_movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='related_to')

    def __str__(self):
        return f"Related: {self.movie.title} → {self.related_movie.title}"

class Watchlist(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    created_at = models.DateTimeField(default=timezone.now)
    def __str__(self):
        return f"{self.profile.full_name} watchlisted {self.movie.title}"

class Rating(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    score = models.FloatField()
    comment = models.TextField(blank=True)
    rated_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.profile.full_name} rated {self.movie.title} ({self.score})"
class Comment(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.profile.full_name} commented on {self.movie.title}"
class Download(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    downloaded_at = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False)
    is_completed = models.BooleanField(default=False)
    def __str__(self):
        return f"{self.profile.full_name} downloaded {self.movie.title}"
class ShareHistory(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    platform = models.CharField(max_length=50)
    shared_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.profile.full_name} shared {self.movie.title} on {self.platform}"

class SearchHistory(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    search_term = models.CharField(max_length=255)
    movie = models.ForeignKey(Movie, on_delete=models.SET_NULL, null=True, blank=True, related_name='search_histories')
    searched_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.movie:
            matched = Movie.objects.filter(title__icontains=self.search_term).first()
            if matched:
                self.movie = matched
        super().save(*args, **kwargs) 


    def __str__(self):
        return f"{self.profile.full_name} searched '{self.search_term}'"
class Notification(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"Notification for {self.profile.full_name}: {self.message}"
class Subscription(models.Model):
    PLAN_CHOICES = [('Basic', 'Basic'), ('Premium', 'Premium')] 
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    plan_name = models.CharField(max_length=20, choices=PLAN_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.email} subscribed to {self.plan_name}"

       
    


class ViewEvent(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.profile.full_name} watched {self.movie.title}"

class CommentLike(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='likes')
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    liked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.profile.full_name} liked comment {self.comment.id}"

class CommentReply(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='replies')
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.profile.full_name} replied to comment {self.comment.id}"

class Trailer(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='trailers')
    title = models.CharField(max_length=200)
    video_url = models.URLField()
    thumbnail_url = models.URLField()
    duration_seconds = models.IntegerField()
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Trailer: {self.title} ({self.movie.title})"    


class WatchSession(models.Model):
    host = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='hosted_sessions')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    participants = models.ManyToManyField(Profile, related_name='joined_sessions')
    started_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    current_timestamp = models.FloatField(default=0.0)  # لحفظ وقت التشغيل الحالي

    def __str__(self):
        return f"جلسة {self.movie.title} بواسطة {self.host.full_name}"
    
    