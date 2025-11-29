# ProGuard/R8 rules - keep okhttp and coroutines
-keep class okhttp3.** { *; }
-keep class kotlinx.coroutines.** { *; }
