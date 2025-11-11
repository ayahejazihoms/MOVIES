class KidsContentFilterMixin:
    """
    فلتر تلقائي للمحتوى المناسب للأطفال بناءً على الملف الشخصي.
    يستخدم داخل أي View يعرض أفلام أو محتوى.
    """

    def filter_kids_content(self, queryset):
        user = self.request.user
        profile = user.profiles.first() if user.is_authenticated else None

        if profile and profile.is_kids_profile:
            return queryset.filter(is_kids_friendly=True)
        return queryset
