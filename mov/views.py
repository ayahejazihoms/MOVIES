from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import permissions
from django.db.models import Count
from rest_framework.generics import ListAPIView
from .models import SearchHistory


from .serializers import RegisterSerializer,ExploreMovieSerializer,MyListMovieSerializer
from .serializers import LoginSerializer,PinCodeSerializer,ProfileInterestSerializer,MovieSerializer,MoviieSerializer
from django.core.cache import cache
from django.core.mail import send_mail
from mov.models import User,Profile,Movie,Genre,Watchlist,Rating, Comment,Download,ViewEvent,Cast,CommentLike,CommentReply,Trailer ,WatchSession
from rest_framework.permissions import IsAuthenticated

import random
from rest_framework.authentication import TokenAuthentication
from .serializers import ProfileCreateSerializer
from .recommendation import get_similar_movies

class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'message': 'تم إنشاء الحساب بنجاح',
                'access': str(refresh.access_token),
                'refresh': str(refresh)
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            return Response({
                'message': 'تم تسجيل الدخول بنجاح',
                'access': str(refresh.access_token),
                'refresh': str(refresh)
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)    

class ForgotPasswordView(APIView):
    def post(self, request):
        email = request.data.get('email')
        user = User.objects.filter(email=email).first()
        if not user:
            return Response({'error': 'البريد غير مرتبط بأي حساب'}, status=status.HTTP_404_NOT_FOUND)

        otp = str(random.randint(1000, 9999))
        cache.set(f'otp_{email}', otp, timeout=300)  # صلاحية 5 دقائق

        send_mail(
            'رمز التحقق من Movees',
            f'رمز التحقق الخاص بك هو: {otp}',
            'noreply@movees.com',
            [email],
            fail_silently=True
        )

        return Response({'message': 'تم إرسال رمز التحقق إلى بريدك الإلكتروني'}, status=status.HTTP_200_OK)   


class OTPVerifyView(APIView):
    def post(self, request):
        email = request.data.get('email')
        otp_input = request.data.get('otp')

        otp_saved = cache.get(f'otp_{email}')
        if not otp_saved:
            return Response({'error': 'انتهت صلاحية الرمز أو غير موجود'}, status=status.HTTP_400_BAD_REQUEST)

        if otp_input != otp_saved:
            return Response({'error': 'رمز التحقق غير صحيح'}, status=status.HTTP_400_BAD_REQUEST)

        cache.delete(f'otp_{email}')
        return Response({'message': 'تم التحقق بنجاح، يمكنك الآن إعادة تعيين كلمة المرور'}, status=status.HTTP_200_OK)



class ResetPasswordView(APIView):
    def post(self, request):
        email = request.data.get('email')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')

        if new_password != confirm_password:
            return Response({'error': 'كلمتا المرور غير متطابقتين'}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.filter(email=email).first()
        if not user:
            return Response({'error': 'المستخدم غير موجود'}, status=status.HTTP_404_NOT_FOUND)

        user.set_password(new_password)
        user.save()
        return Response({'message': 'تم تعيين كلمة المرور الجديدة بنجاح'}, status=status.HTTP_200_OK)


from mov.models import Profile

class UpdateOrCreateProfileAPIView(APIView):
    def post(self, request):
        profile, created = Profile.objects.get_or_create(user=request.user)
        serializer = ProfileCreateSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            message = 'تم تحديث الملف الشخصي' if not created else 'تم إنشاء الملف الشخصي'
            return Response({'message': message, 'data': serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class SetPinCodeAPIView(APIView):
    def post(self, request):
        try:
            profile = Profile.objects.filter(user=request.user).latest('created_at')
        except Profile.DoesNotExist:
            return Response({'error': 'No profile found for this user'}, status=status.HTTP_404_NOT_FOUND)

        serializer = PinCodeSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'PIN code set successfully'}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class SaveProfileInterestsAPIView(APIView):
    def post(self, request):
        try:
            profile = Profile.objects.filter(user=request.user).latest('created_at')
        except Profile.DoesNotExist:
            return Response({'error': 'No profile found for this user'}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProfileInterestSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Interests saved successfully'}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MostViewedMoviesAPIView(APIView):
    def get(self, request):
        movies = Movie.objects.annotate(
            views_count=Count('viewevent')
        )

        # ✅ فلترة الأطفال إذا كان المستخدم مسجل وله ملف شخصي مخصص للأطفال
        user = request.user
        if user.is_authenticated:
            profile = user.profile
            if profile and profile.is_kids_profile:
                movies = movies.filter(is_kids_friendly=True)

        movies = movies.order_by('-views_count')[:10]
        serializer = MovieSerializer(movies, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

from django.utils import timezone
    

class NewReleasesAPIView(APIView):
    def get(self, request):
        current_year = timezone.now().year
        recent_movies = Movie.objects.filter(
            release_year__gte=current_year - 1
        )

        user = request.user
        profile = None

        # التحقق من وجود مستخدم مسجل وملف شخصي
        if user.is_authenticated and not user.is_guest:
            profile = user.profile

        # فلترة المحتوى إذا كان الملف الشخصي للأطفال
        if profile and profile.is_kids_profile:
            recent_movies = recent_movies.filter(is_kids_friendly=True)

        recent_movies = recent_movies.order_by('-release_year')[:10]
        serializer = MovieSerializer(recent_movies, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
      
from rest_framework.permissions import IsAuthenticatedOrReadOnly
    

class MovieSearchAPIView(ListAPIView):
    serializer_class = ExploreMovieSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        user = self.request.user
        profile = None

        # التحقق من وجود مستخدم مسجل وله ملف شخصي
        if user.is_authenticated and not user.is_guest:
            profile = user.profile

            # تسجيل سجل البحث
            if profile and query:
                try:
                    SearchHistory.objects.create(
                        profile=profile,
                        search_term=query
                    )
                except Exception as e:
                    print("خطأ في تسجيل البحث:", e)

        # فلترة نتائج البحث
        movies = Movie.objects.filter(title__icontains=query)

        # إذا كان الملف الشخصي للأطفال، فلتر النتائج
        if profile and profile.is_kids_profile:
            movies = movies.filter(is_kids_friendly=True)

        # إذا لم يكن هناك مستخدم مسجل، يمكن لاحقًا استخدام جلسة أو إعداد مؤقت لتفعيل وضع الطفل
        # مثال: request.session.get('is_kids_mode', False)

        return movies

    
   
    




class MovieCategoriesAPIView(APIView):
    def get(self, request):
        user = request.user
        profile = None

        # التحقق من وجود مستخدم مسجل وله ملف شخصي
        if user.is_authenticated and not user.is_guest:
            profile = user.profile

        # إذا كان الملف الشخصي للأطفال، نعرض فقط التصنيفات المرتبطة بأفلام مناسبة للأطفال
        if profile and profile.is_kids_profile:
            genres = Genre.objects.filter(
                movies__is_kids_friendly=True
            ).distinct().values_list('name', flat=True)
        else:
            genres = Genre.objects.values_list('name', flat=True)

        return Response(genres)


class MostPopularMoviesAPIView(APIView):
    def get(self, request):
        user = request.user
        profile = None

        # التحقق من وجود مستخدم مسجل وله ملف شخصي
        if user.is_authenticated and not user.is_guest:
            profile = user.profile

        # جلب الأفلام الأكثر شعبية
        movies = Movie.objects.order_by('-popularity_score')

        # فلترة المحتوى إذا كان الملف الشخصي للأطفال
        if profile and profile.is_kids_profile:
            movies = movies.filter(is_kids_friendly=True)

        movies = movies[:10]
        serializer = ExploreMovieSerializer(movies, many=True)
        return Response(serializer.data)
   

class MyListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        movies = user.saved_movies.all()
        serializer = MyListMovieSerializer(movies, many=True)
        return Response(serializer.data)


class AddToMyListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        movie_id = request.data.get('movie_id')
        user = request.user

        if not movie_id:
            return Response({"error": "يجب إرسال movie_id"}, status=400)

        try:
            movie = Movie.objects.get(id=movie_id)
        except Movie.DoesNotExist:
            return Response({"error": "الفيلم غير موجود"}, status=404)

        movie.saved_by.add(user)
        return Response({"message": "تمت إضافة الفيلم إلى قائمتك"}, status=201)   

from rest_framework.permissions import AllowAny
class MovieDetailAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug):
        try:
            movie = Movie.objects.get(slug=slug)
        except Movie.DoesNotExist:
            return Response({"error": "الفيلم غير موجود"}, status=404)

        user = request.user
        profile = None

        # التحقق من وجود ملف شخصي للأطفال
        if user.is_authenticated and not user.is_guest:
            profile = user.profile

        # منع عرض الفيلم إذا لم يكن مناسبًا للأطفال
        if profile and profile.is_kids_profile and not movie.is_kids_friendly:
            return Response({"error": "هذا المحتوى غير مناسب للأطفال"}, status=403)

        # استرجاع الممثلين المرتبطين بالفيلم
        cast_list = [
            {
                "actor_name": cast.actor_name,
                "role": cast.role
            }
            for cast in Cast.objects.filter(movie=movie)
        ]

        data = {
            "title": movie.title,
            "description": movie.description,
            "release_year": movie.release_year,
            "category": movie.category,
            "region": movie.region,
            "poster_url": movie.poster_url,
            "video_url": movie.video_url,
            "genres": [genre.name for genre in movie.genres.all()],
            "rating": movie.popularity_score,
            "subtitles": True,
            "age_rating": "13+",
            "is_featured": movie.is_featured,
            "actions": {
                "play": True,
                "download": True
            },
            "cast": cast_list
        }

        return Response(data)




class RateMovieAPIView(APIView):
     permission_classes = [IsAuthenticated]

     def post(self, request, slug):
        score = request.data.get("score")
        comment = request.data.get("comment", "")
        profile = request.user.profile

        # التحقق من وجود ملف شخصي
        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بالمستخدم"}, status=400)

        # التحقق من التقييم
        try:
            score = float(score)
            if score < 1 or score > 5:
                raise ValueError
        except (TypeError, ValueError):
            return Response({"error": "التقييم يجب أن يكون رقمًا بين 1 و 5"}, status=400)

        # التحقق من وجود الفيلم
        try:
            movie = Movie.objects.get(slug=slug)
        except Movie.DoesNotExist:
            return Response({"error": "الفيلم غير موجود"}, status=404)

        # تحديث أو إنشاء التقييم
        rating, created = Rating.objects.update_or_create(
            profile=profile,
            movie=movie,
            defaults={"score": score, "comment": comment}
        )

        return Response({
            "message": "تم تسجيل التقييم" if created else "تم تحديث التقييم",
            "score": rating.score,
            "comment": rating.comment
        }, status=201)
from django.db.models import Avg, Count

class MovieRatingStatsAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, movie_id):
        stats = Rating.objects.filter(movie_id=movie_id).aggregate(
            average=Avg('score'),
            total=Count('id')
        )
        return Response({
            "average_rating": round(stats['average'] or 0, 1),
            "total_users": stats['total']
        })        

class AddCommentAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, slug):
        text = request.data.get("text")
        profile = request.user.profile

        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بهذا المستخدم"}, status=400)

        if not text:
            return Response({"error": "يرجى كتابة التعليق"}, status=400)

        try:
            movie = Movie.objects.get(slug=slug)
        except Movie.DoesNotExist:
            return Response({"error": "الفيلم غير موجود"}, status=404)

        Comment.objects.create(profile=profile, movie=movie, text=text)

        return Response({"message": "تم إضافة التعليق"}, status=201)    


class DownloadMovieAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, slug):
        profile, created = Profile.objects.get_or_create(user=request.user)
      
        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بهذا المستخدم"}, status=400)

        try:
            movie = Movie.objects.get(slug=slug)
        except Movie.DoesNotExist:
            return Response({"error": "الفيلم غير موجود"}, status=404)

        is_completed = request.data.get("is_completed", False)
        is_deleted = request.data.get("is_deleted", False)

        download, created = Download.objects.update_or_create(
            profile=profile,
            movie=movie,
            defaults={
                "is_completed": is_completed,
                "is_deleted": is_deleted
            }
        )

        return Response({
            "message": "تم تسجيل التحميل" if created else "تم تحديث حالة التحميل",
            "is_completed": download.is_completed,
            "is_deleted": download.is_deleted
        }, status=201)     


class ViewMovieAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, slug):
        profile = request.user.profile

        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بهذا المستخدم"}, status=400)

        try:
            movie = Movie.objects.get(slug=slug)
        except Movie.DoesNotExist:
            return Response({"error": "الفيلم غير موجود"}, status=404)

        # منع تسجيل المشاهدة إذا كان الملف الشخصي للأطفال والفيلم غير مناسب
        if profile.is_kids_profile and not movie.is_kids_friendly:
            return Response({"error": "هذا المحتوى غير مناسب للأطفال"}, status=403)

        ViewEvent.objects.create(profile=profile, movie=movie)

        return Response({"message": "تم تسجيل المشاهدة"}, status=201)
    


class MovieCommentsAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug):
        try:
            movie = Movie.objects.get(slug=slug)
        except Movie.DoesNotExist:
            return Response({"error": "الفيلم غير موجود"}, status=404)

        comments = Comment.objects.filter(movie=movie).order_by('-created_at')

        data = [
            {
                "id": comment.id,
                "user": comment.profile.full_name,
                "text": comment.text,
                "likes": comment.likes.count(),  # إذا كان لديك علاقة إعجاب
                "created_at": comment.created_at
            }
            for comment in comments
        ]

        return Response({"comments": data})     

class LikeCommentAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, comment_id):
        profile = request.user.profile
        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بهذا المستخدم"}, status=400)

        try:
            comment = Comment.objects.get(id=comment_id)
        except Comment.DoesNotExist:
            return Response({"error": "التعليق غير موجود"}, status=404)

        # منع التكرار
        if CommentLike.objects.filter(comment=comment, profile=profile).exists():
            return Response({"message": "تم الإعجاب مسبقًا"}, status=200)

        CommentLike.objects.create(comment=comment, profile=profile)
        return Response({"message": "تم تسجيل الإعجاب"}, status=201)   


class UnlikeCommentAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, comment_id):
        profile = request.user.profile
        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بهذا المستخدم"}, status=400)

        try:
            comment = Comment.objects.get(id=comment_id)
        except Comment.DoesNotExist:
            return Response({"error": "التعليق غير موجود"}, status=404)

        like = CommentLike.objects.filter(comment=comment, profile=profile).first()
        if not like:
            return Response({"message": "لم يتم الإعجاب مسبقًا"}, status=200)

        like.delete()
        return Response({"message": "تم حذف الإعجاب"}, status=204)     


class ReplyToCommentAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, comment_id):
        profile = request.user.profile
        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بالمستخدم"}, status=400)

        text = request.data.get("text")
        if not text:
            return Response({"error": "نص الرد مطلوب"}, status=400)

        try:
            comment = Comment.objects.get(id=comment_id)
        except Comment.DoesNotExist:
            return Response({"error": "التعليق غير موجود"}, status=404)

        CommentReply.objects.create(
            comment=comment,
            profile=profile,
            text=text
        )

        return Response({"message": "تم إضافة الرد بنجاح"}, status=201)    

class CommentRepliesAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, comment_id):
        try:
            comment = Comment.objects.get(id=comment_id)
        except Comment.DoesNotExist:
            return Response({"error": "التعليق غير موجود"}, status=404)

        replies = CommentReply.objects.filter(comment=comment).order_by('-created_at')

        data = [
            {
                "id": reply.id,
                "user": reply.profile.full_name,
                "text": reply.text,
                "created_at": reply.created_at
            }
            for reply in replies
        ]

        return Response({"replies": data})    


class DeleteCommentReplyAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, reply_id):
        profile = request.user.profile
        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بالمستخدم"}, status=400)

        try:
            reply = CommentReply.objects.get(id=reply_id, profile=profile)
        except CommentReply.DoesNotExist:
            return Response({"error": "الرد غير موجود أو لا يخصك"}, status=404)

        reply.delete()
        return Response({"message": "تم حذف الرد بنجاح"}, status=204)    

class DeleteCommentAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, comment_id):
        profile = request.user.profile
        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بالمستخدم"}, status=400)

        try:
            comment = Comment.objects.get(id=comment_id, profile=profile)
        except Comment.DoesNotExist:
            return Response({"error": "التعليق غير موجود أو لا يخصك"}, status=404)

        comment.delete()
        return Response({"message": "تم حذف التعليق بنجاح"}, status=204)   

class MovieTrailersAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, movie_id):
        try:
            movie = Movie.objects.get(id=movie_id)
        except Movie.DoesNotExist:
            return Response({"error": "الفيلم غير موجود"}, status=404)

        user = request.user
        profile = None

        # التحقق من وجود ملف شخصي للأطفال
        if user.is_authenticated and not user.is_guest:
            profile = user.profile

        # منع عرض التريلرات إذا كان الفيلم غير مناسب للأطفال
        if profile and profile.is_kids_profile and not movie.is_kids_friendly:
            return Response({"error": "هذا المحتوى غير مناسب للأطفال"}, status=403)

        trailers = Trailer.objects.filter(movie=movie).order_by('-uploaded_at')

        data = [
            {
                "title": trailer.title,
                "video_url": trailer.video_url,
                "thumbnail_url": trailer.thumbnail_url,
                "duration": trailer.duration_seconds
            }
            for trailer in trailers
        ]

        return Response({"trailers": data})
  

class AllTrailersAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        trailers = Trailer.objects.all().order_by('-uploaded_at')

        data = [
            {
                "id": trailer.id,
                "title": trailer.title,
                "movie": trailer.movie.title,
                "video_url": trailer.video_url,
                "thumbnail_url": trailer.thumbnail_url,
                "duration": trailer.duration_seconds
            }
            for trailer in trailers
        ]

        return Response({"trailers": data})    


class SimilarMoviesAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, movie_id):
        try:
            movie = Movie.objects.get(id=movie_id)
        except Movie.DoesNotExist:
            return Response({"error": "الفيلم غير موجود"}, status=404)

        user = request.user
        profile = None

        # التحقق من وجود ملف شخصي للأطفال
        if user.is_authenticated and not user.is_guest:
            profile = user.profile

        # جلب الأفلام المشابهة
        similar_movies = get_similar_movies(movie_id)

        # فلترة الأفلام إذا كان الملف الشخصي للأطفال
        if profile and profile.is_kids_profile:
            similar_movies = similar_movies.filter(is_kids_friendly=True)

        data = [
            {
                "id": m.id,
                "title": m.title,
                "poster_url": m.poster_url,
                "description": m.description
            }
            for m in similar_movies
        ]

        return Response({"similar_movies": data})

    
    



class FilteredMoviesAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        categories = request.data.get('categories', [])
        genres = request.data.get('genres', [])
        regions = request.data.get('regions', [])
        year = request.data.get('year')
        sort = request.data.get('sort', 'popularity')

        user = request.user
        profile = None

        # التحقق من وجود ملف شخصي للأطفال
        if not user.is_guest:
            profile = user.profile

        movies = Movie.objects.all()

        # فلترة المحتوى إذا كان الملف الشخصي للأطفال
        if profile and profile.is_kids_profile:
            movies = movies.filter(is_kids_friendly=True)

        # فلترة التصنيفات
        if categories:
            movies = movies.filter(category__in=categories)

        # فلترة الأنواع (genres)
        if genres:
            movies = movies.filter(genres__name__in=genres).distinct()

        # فلترة المناطق
        if regions and "All Regions" not in regions:
            movies = movies.filter(region__in=regions)

        # فلترة السنة
        if year and year != "All Periods":
            try:
                year = int(year)
                movies = movies.filter(release_year=year)
            except ValueError:
                pass  # تجاهل السنة إذا كانت غير رقمية

        # الترتيب
        if sort == "popularity":
            movies = movies.order_by('-popularity_score')
        elif sort == "latest":
            movies = movies.order_by('-release_year')

        # تحويل النتائج إلى JSON
        data = [
            {
                "id": m.id,
                "title": m.title,
                "poster_url": m.poster_url,
                "description": m.description,
                "release_year": m.release_year,
                "region": m.region,
                "category": m.category
            }
            for m in movies
        ]

        return Response({"results": data})


class ProfileDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = request.user.profile
        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بالحساب"}, status=404)

        return Response({
            "full-name": profile.full_name,
            "email": request.user.email,
            "profile_image": profile.profile_image.url if profile.profile_image and hasattr(profile.profile_image, 'url') else None,
})
        
            
       
      
class EditProfileAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        profile = request.user.profile
        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بالحساب"}, status=404)

        data = request.data

        # تحديث الحقول العادية
        profile.full_name = data.get("full_name", profile.full_name)
        profile.gender = data.get("gender", profile.gender)
        profile.is_kids_profile = data.get("is_kids_profile", profile.is_kids_profile)
        profile.is_group_watch_enabled = data.get("is_group_watch_enabled", profile.is_group_watch_enabled)
        profile.pin_code = data.get("pin_code", profile.pin_code)
        profile.email = data.get("email", profile.email)

        # تحديث الاهتمامات (genres)
        interests = data.get("interests")  # قائمة من أسماء الأنواع
        if interests is not None:
            genres = Genre.objects.filter(name__in=interests)
            profile.interests.set(genres)

        profile.save()

        return Response({
            "message": "تم تحديث الملف الشخصي بنجاح",
            "profile": {
                "full_name": profile.full_name,
                "gender": profile.gender,
                "is_kids_profile": profile.is_kids_profile,
                "is_group_watch_enabled": profile.is_group_watch_enabled,
                "pin_code": profile.pin_code,
                "email": profile.email,
                "interests": [genre.name for genre in profile.interests.all()]
            }
        })


class ChangePasswordAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")

        if not old_password or not new_password:
            return Response({"error": "يرجى إدخال كلمة المرور القديمة والجديدة"}, status=400)

        if not user.check_password(old_password):
            return Response({"error": "كلمة المرور القديمة غير صحيحة"}, status=403)

        user.set_password(new_password)
        user.save()

        return Response({"message": "تم تغيير كلمة المرور بنجاح"}, status=200)

class UpdateProfileImageRawAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request):
        try:
            profile = Profile.objects.get(user=request.user)
        except Profile.DoesNotExist:
            return Response({'error': 'الملف الشخصي غير موجود'}, status=status.HTTP_404_NOT_FOUND)

        image = request.FILES.get('profile_image')
        if not image:
            return Response({'error': 'يرجى إرسال صورة في الحقل profile_image'}, status=status.HTTP_400_BAD_REQUEST)

        profile.profile_image = image
        profile.save()

        return Response({
            'message': 'تم تحديث الصورة بنجاح',
            'image_url': profile.profile_image.url
        }, status=status.HTTP_200_OK)   
import os
        

class DeleteProfileImageAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        try:
            profile = Profile.objects.get(user=request.user)
        except Profile.DoesNotExist:
            return Response({'error': 'الملف الشخصي غير موجود'}, status=status.HTTP_404_NOT_FOUND)

        if profile.profile_image:
            image_path = profile.profile_image.path
            profile.profile_image.delete(save=False)  # حذف من قاعدة البيانات
            if os.path.exists(image_path):
                os.remove(image_path)  # حذف من النظام
            profile.save()
            return Response({'message': 'تم حذف الصورة بنجاح'}, status=status.HTTP_200_OK)
        else:
            return Response({'message': 'لا توجد صورة لحذفها'}, status=status.HTTP_400_BAD_REQUEST)         

from .models import Movie, SearchHistory, ViewEvent, Download, Rating, ShareHistory, Watchlist

from django.db.models import Count

class TopSearchAPIView(APIView):
    def get(self, request):
        user = request.user
        profile = None

        # التحقق من وجود ملف شخصي للأطفال
        if user.is_authenticated and not user.is_guest:
            profile = user.profile

        # جلب الأفلام التي تم البحث عنها، مع عدد مرات البحث
        movies = Movie.objects.annotate(
            search_count=Count('search_histories')
        ).filter(search_count__gt=0)

        # فلترة المحتوى إذا كان الملف الشخصي للأطفال
        if profile and profile.is_kids_profile:
            movies = movies.filter(is_kids_friendly=True)

        movies = movies.order_by('-search_count')[:10]

        results = []
        for movie in movies:
            genres = [genre.name for genre in movie.genres.all()]
            episode_count = movie.trailers.count() if movie.category != "Movie" else 1

            results.append({
                "title": movie.title,
                "genres": genres,
                "category": movie.category,
                "poster_url": movie.poster_url,
                "episode_count": episode_count,
                "search_count": movie.search_count,
            })

        return Response({"top_searches": results})

class CreateWatchSessionAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        profile = request.user.profile
        movie_id = request.data.get("movie_id")

        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بالمستخدم"}, status=400)

        if not profile.is_group_watch_enabled:
            return Response({"error": "المشاهدة الجماعية غير مفعّلة لهذا الملف"}, status=403)

        try:
            movie = Movie.objects.get(id=movie_id)
        except Movie.DoesNotExist:
            return Response({"error": "الفيلم غير موجود"}, status=404)

        session = WatchSession.objects.create(host=profile, movie=movie)
        session.participants.add(profile)  # المضيف ينضم تلقائيًا

        return Response({
            "message": "تم إنشاء جلسة مشاهدة جماعية",
            "session_id": session.id,
            "movie_title": movie.title,
            "started_at": session.started_at
        }, status=201)

class JoinWatchSessionAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        profile = request.user.profile
        session_id = request.data.get("session_id")

        if not profile:
            return Response({"error": "لا يوجد ملف شخصي مرتبط بالمستخدم"}, status=400)

        try:
            session = WatchSession.objects.get(id=session_id, is_active=True)
        except WatchSession.DoesNotExist:
            return Response({"error": "الجلسة غير موجودة أو منتهية"}, status=404)

        # التحقق من أن المستخدم ليس مشاركًا بالفعل
        if session.participants.filter(id=profile.id).exists():
            return Response({"message": "أنت بالفعل ضمن الجلسة"}, status=200)

        session.participants.add(profile)

        return Response({
            "message": "تم الانضمام إلى الجلسة بنجاح",
            "session_id": session.id,
            "movie_title": session.movie.title,
            "host": session.host.full_name,
            "started_at": session.started_at
        }, status=200)

from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render

@staff_member_required
def custom_dashboard(request):
    return render(request, 'admin/custom_dashboard.html')        
        

        