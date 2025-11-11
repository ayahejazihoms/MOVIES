from django.urls import path
from .views import RegisterView,SetPinCodeAPIView,LoginView, ForgotPasswordView, SaveProfileInterestsAPIView,OTPVerifyView, ResetPasswordView,UpdateOrCreateProfileAPIView,MostViewedMoviesAPIView,NewReleasesAPIView,  MovieSearchAPIView,  MovieSearchAPIView
from .views import  MovieCategoriesAPIView,MostPopularMoviesAPIView,MyListAPIView,AddToMyListAPIView,MovieDetailAPIView, RateMovieAPIView,AddCommentAPIView,DownloadMovieAPIView,ViewMovieAPIView,MovieCommentsAPIView,LikeCommentAPIView,UnlikeCommentAPIView,ReplyToCommentAPIView,CommentRepliesAPIView , DeleteCommentReplyAPIView
from .views import DeleteCommentAPIView,MovieTrailersAPIView,AllTrailersAPIView,SimilarMoviesAPIView, FilteredMoviesAPIView,MovieRatingStatsAPIView , ProfileDetailAPIView
from .views import EditProfileAPIView ,ChangePasswordAPIView,TopSearchAPIView,CreateWatchSessionAPIView , JoinWatchSessionAPIView, UpdateProfileImageRawAPIView
from .views import custom_dashboard ,  DeleteProfileImageAPIView

urlpatterns = [
  
    path('register/', RegisterView.as_view()),
    path('login/', LoginView.as_view()),
    path('forgot-password/', ForgotPasswordView.as_view()),
    path('verify-otp/', OTPVerifyView.as_view()),
    path('reset-password/',  ResetPasswordView.as_view()),
    path('UpdateOrCreateProfileAPIView', UpdateProfileImageRawAPIView.as_view(), name='create-profile'),
    path('set-pin/', SetPinCodeAPIView.as_view(), name='set-pin'),
    path('profile/interests/', SaveProfileInterestsAPIView.as_view(), name='profile-interests'),
    path('movies/most-viewed/', MostViewedMoviesAPIView.as_view(), name='most-viewed-movies'),
    path('movies/new-releases/', NewReleasesAPIView.as_view(), name='new-releases'),
    path('movies/search/', MovieSearchAPIView.as_view(), name='movie-search'),
    path('movies/categories/', MovieCategoriesAPIView.as_view(), name='movie-categories'),
    path('movies/most-popular/', MostPopularMoviesAPIView.as_view(), name='most-popular-movies'),
    path('user/my-list/', MyListAPIView.as_view(), name='my-list'),
    path('user/my-list/add/', AddToMyListAPIView.as_view(), name='add-to-my-list'),
    path('movie/<slug:slug>/', MovieDetailAPIView.as_view(), name='movie-detail'),
    path('movie/<slug:slug>/rate/', RateMovieAPIView.as_view(), name='rate-movie'),
    path('movie/<slug:slug>/addcomment/', AddCommentAPIView.as_view(), name='add-comment'), 
    path('movie/<slug:slug>/download/', DownloadMovieAPIView.as_view(), name='download-movie'),
    path('movie/<slug:slug>/view/', ViewMovieAPIView.as_view(), name='view-movie'),
    path('movie/<slug:slug>/comments/', MovieCommentsAPIView.as_view(), name='movie-comments'),
    path('comment/<int:comment_id>/like/', LikeCommentAPIView.as_view(), name='comment-like'),   
    path('comment/<int:comment_id>/unlike/', UnlikeCommentAPIView.as_view(), name='comment-unlike'), 
    path('comment/<int:comment_id>/reply/', ReplyToCommentAPIView.as_view(), name='comment-reply'), 
    path('comment/<int:comment_id>/replies/', CommentRepliesAPIView.as_view(), name='comment-replies'), 
     path('comment/reply/<int:reply_id>/delete/', DeleteCommentReplyAPIView.as_view(), name='comment-reply-delete'),    
      path('comment/<int:comment_id>/delete/', DeleteCommentAPIView.as_view(), name='comment-delete'), 
       path('movies/<int:movie_id>/trailers/', MovieTrailersAPIView.as_view(), name='movie-trailers'),
      path('trailers/', AllTrailersAPIView.as_view(), name='all-trailers'),
      path('movies/<int:movie_id>/similar/', SimilarMoviesAPIView.as_view(), name='similar-movies'),
      path('movies/filter/',  FilteredMoviesAPIView.as_view(), name='filtered-movies'),
      path('movies/<int:movie_id>/rating-stats/', MovieRatingStatsAPIView.as_view(), name='rating-stats'),
      path('profile/', ProfileDetailAPIView.as_view(), name='profile-detail'),
      path('profile/edit/', EditProfileAPIView.as_view(), name='edit-profile'), 
     path('profile/change-password/', ChangePasswordAPIView.as_view(), name='change-password'),
      path('update-profile-image-raw/', UpdateProfileImageRawAPIView.as_view(), name='update-profile-image-raw'),
       path('delete-profile-image/', DeleteProfileImageAPIView.as_view(), name='delete-profile-image'),

      path('top-searches/', TopSearchAPIView.as_view(), name='top-searches'),
      path('watch-session/create/', CreateWatchSessionAPIView.as_view(), name='watch-session'),
      path('watch-session/join/', JoinWatchSessionAPIView.as_view(), name='join-session'),
      path('admin/custom-dashboard/', custom_dashboard, name='custom_dashboard'),
]

 
    
    
     

