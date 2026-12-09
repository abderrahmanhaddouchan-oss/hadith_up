[app]
title = خدمات الحديث والآثار
package.name = tadhlilalsiab
package.domain = org.hadith.khidmat

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,js,css,html,db,enc,part1,part2,part3,part4,part5,part6,part7,part8,part9,part10,xml

version = 1.2
requirements = hostpython3==3.11.6,python3==3.11.6,kivy==2.3.0,pyjnius,android

# دعم المعالجات الحديثة (64-bit) والمعالجات الأقدم معاً لضمان التثبيت على كل الهواتف
android.archs = arm64-v8a

orientation = portrait
fullscreen = 0

# الصلاحيات المتوافقة مع أندرويد 13 و 14 و 15
android.permissions = INTERNET,ACCESS_NETWORK_STATE

# إعدادات الأندرويد الحديثة والمستقرة
android.api = 34
android.minapi = 24
android.build_tools_version = 34.0.0
android.ndk = 25b
android.accept_sdk_license = True

# السماح بالاتصال المحلي http://127.0.0.1 بدون الحاجة لملف xml خارجي يسبب أخطاء البناء

[buildozer]
log_level = 2
warn_on_root = 0
android.add_resources = res
android.manifest.application_attrs = android:usesCleartextTraffic="true" android:networkSecurityConfig="@xml/network_security_config"
