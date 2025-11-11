from django.contrib import admin

from .models import (
    User, Profile, Genre, Movie, Cast, RelatedMovie,
    Watchlist, Rating, Comment, Download, ShareHistory,
    SearchHistory, Notification, Subscription,ViewEvent,CommentLike,CommentReply,Trailer
)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'show_image')

    def show_image(self, obj):
        if obj.profile_image:
            return format_html('<img src="{}" width="50" height="50" />', obj.profile_image.url)
        return "لا توجد صورة"
    show_image.short_description = 'الصورة'


admin.site.register(User)
admin.site.register(Profile, ProfileAdmin)


admin.site.register(Genre)
# admin.site.register(Movie)
admin.site.register(Cast)
admin.site.register(RelatedMovie)
admin.site.register(Watchlist)
admin.site.register(Rating)
admin.site.register(Comment)
admin.site.register(Download)
admin.site.register(ShareHistory)
admin.site.register(SearchHistory)
admin.site.register(Notification)
admin.site.register(Subscription)



admin.site.register(ViewEvent)
admin.site.register(CommentLike)
admin.site.register(CommentReply)
admin.site.register(Trailer)


class MovieAdmin(admin.ModelAdmin):
    class Media:
        js = [
            'js/countUp.min.js',
            'js/dashboard.js',
        ]

admin.site.register(Movie, MovieAdmin)
from django.utils.html import format_html

