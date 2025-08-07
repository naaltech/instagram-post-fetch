# 🔐 API Configuration
# Bu dosyayı config.py olarak kaydedin ve kendi bilgilerinizle güncelleyin
# ⚠️ Bu dosyayı config.py olarak kopyalayın ve gerçek anahtarlarınızı girin

# 📊 Supabase ayarları
# https://supabase.com adresinden projenizin bilgilerini alın
SUPABASE_URL = "https://your-project-id.supabase.co"  # Supabase proje URL'nizi buraya yazın
SUPABASE_KEY = "your-anon-public-key-here"  # Supabase anon/public anahtarınızı buraya yazın

# 🖼️ ibb.co API ayarları  
# https://api.imgbb.com/ adresinden ücretsiz API anahtarı alın
IBB_API_KEY = "your-imgbb-api-key-here"  # ibb.co API anahtarınızı buraya yazın

# 📱 Instagram hesap bilgileri (session_creator.py ile otomatik oluşturulur)
# Bu bilgiler sadece session oluşturmak için kullanılır
# session_creator.py çalıştırdığınızda bu bilgileri gireceksiniz
INSTAGRAM_USERNAME = "your_instagram_username"  # Instagram kullanıcı adınız
INSTAGRAM_PASSWORD = "your_instagram_password"  # Instagram şifreniz

# 🎯 İşlenecek hesaplar listesi
# Buraya istediğiniz Instagram hesaplarını ekleyebilirsiniz
TARGET_ACCOUNTS = [
    "naaltech",
    "nevzatayazanadolulisesi_", 
    "tiyatronaal",
    "naalfest",
    "naalfelsefe",
    "naalbilim",
    "nevzatayazfbc",
    "naalenglishclub",
    "naalisaretdili",
    "naalgsd",
    "naalmunazara",
    "naal_zirve",
    "naalmuzikatolyesi",
    "naalsporatolyesi",
    "naalcevre",
    "naalgirisimcilik",
    "naalhack",
    "tedxnevzatayaz",
    "naalfoto",
    "nevzatayazmunclub",
    "naalspor",
    "naaldance",
    "naal_7",
    "naalkutuphane",
    "nevmunofficial",
    "tasariminatolyesi",
    "naal.spor"
]

# ⚙️ Script ayarları
POST_LIMIT_PER_ACCOUNT = 20  # Her hesaptan kaç post çekilecek
DELAY_BETWEEN_ACCOUNTS = 5   # Hesaplar arası bekleme süresi (saniye)
DELAY_BETWEEN_POSTS = 2      # Postlar arası bekleme süresi (saniye)

# 📝 Supabase tablo adı
SUPABASE_TABLE = "posts_instagram"

# 🔧 Debug modu (detaylı log için True yapın)
DEBUG_MODE = False
