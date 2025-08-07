from instagrapi import Client
from pprint import pprint
from supabase import create_client
import requests
import json
import io
from PIL import Image
import time
import random
from datetime import datetime, timezone

# Config dosyasından ayarları al
try:
    from config import (
        SUPABASE_URL, SUPABASE_KEY, IBB_API_KEY,
        TARGET_ACCOUNTS, POST_LIMIT_PER_ACCOUNT,
        DELAY_BETWEEN_ACCOUNTS, DELAY_BETWEEN_POSTS,
        SUPABASE_TABLE, DEBUG_MODE
    )
except ImportError:
    print("❌ config.py dosyası bulunamadı! Lütfen config.example.py dosyasını config.py olarak kopyalayın ve API anahtarlarınızı ekleyin.")
    print("📋 Gerekli adımlar:")
    print("   1. config.example.py dosyasını config.py olarak kopyalayın")
    print("   2. config.py dosyasındaki API anahtarlarını güncelleyin")
    print("   3. python session_creator.py komutunu çalıştırın")
    print("   4. python main.py komutunu çalıştırın")
    exit(1)

def upload_image_to_ibb(image_url, filename):
    """Resmi ibb.co'ya yükler ve link döner"""
    try:
        # Resmi indir
        response = requests.get(image_url)
        if response.status_code != 200:
            print(f"Resim indirilemedi: {image_url}")
            return None
        
        # JPEG formatına dönüştür
        image = Image.open(io.BytesIO(response.content))
        if image.mode in ('RGBA', 'P'):
            image = image.convert('RGB')
        
        # Resmi bytes'a dönüştür
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='JPEG', quality=90)
        img_byte_arr = img_byte_arr.getvalue()
        
        # ibb.co'ya yükle
        files = {'image': (filename, img_byte_arr, 'image/jpeg')}
        data = {'key': IBB_API_KEY}
        
        upload_response = requests.post('https://api.imgbb.com/1/upload', files=files, data=data)
        
        if upload_response.status_code == 200:
            result = upload_response.json()
            if result.get('success'):
                return result['data']['url']
        
        print(f"ibb.co yükleme hatası: {upload_response.text}")
        return None
        
    except Exception as e:
        print(f"Resim yükleme hatası: {str(e)}")
        return None

def process_media_images(media):
    """Medya içindeki resimleri işler ve ibb.co linklerini döner"""
    image_links = []
    
    try:
        # Carousel post ise
        if hasattr(media, 'resources') and media.resources:
            for i, resource in enumerate(media.resources):
                if hasattr(resource, 'thumbnail_url') and resource.thumbnail_url:
                    filename = f"post_{media.code}_img_{i+1}.jpg"
                    uploaded_url = upload_image_to_ibb(str(resource.thumbnail_url), filename)
                    if uploaded_url:
                        image_links.append(uploaded_url)
        
        # Tek resim ise
        elif hasattr(media, 'image_versions2') and media.image_versions2:
            if hasattr(media.image_versions2, 'candidates') and media.image_versions2.candidates:
                # En yüksek kaliteli resmi al (ilk candidate genellikle en yüksek kalite)
                main_image = media.image_versions2.candidates[0]
                if hasattr(main_image, 'url'):
                    filename = f"post_{media.code}.jpg"
                    uploaded_url = upload_image_to_ibb(main_image.url, filename)
                    if uploaded_url:
                        image_links.append(uploaded_url)
    
    except Exception as e:
        print(f"Resim işleme hatası: {str(e)}")
    
    return image_links

def check_post_exists(supabase, post_link):
    """Postun zaten veritabanında olup olmadığını kontrol eder"""
    try:
        result = supabase.table(SUPABASE_TABLE).select('id').eq('post_link', post_link).execute()
        return len(result.data) > 0
    except Exception as e:
        print(f"Veritabanı kontrol hatası: {str(e)}")
        return False

def insert_post_to_supabase(supabase, post_data):
    """Postu Supabase'e ekler"""
    try:
        result = supabase.table(SUPABASE_TABLE).insert(post_data).execute()
        return result.data[0] if result.data else None
    except Exception as e:
        print(f"Veritabanı ekleme hatası: {str(e)}")
        return None

def process_instagram_posts():
    """Instagram postlarını işler ve Supabase'e ekler"""
    
    # Config'den ayarları al
    target_usernames = TARGET_ACCOUNTS
    post_limit = POST_LIMIT_PER_ACCOUNT
    
    print(f"🎯 {len(target_usernames)} hesap taranacak")
    print(f"📊 Her hesaptan {post_limit} post çekilecek")
    
    # Supabase bağlantısı
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    # Instagram bağlantısı
    cl = Client()
    cl.load_settings("session.json")
    
    # Session'dan login yap (kullanıcı adı ve şifre gerekmez)
    try:
        # Session'daki bilgilerle otomatik login
        user_info = cl.user_info(cl.user_id)
        print(f"📱 Session'dan giriş yapıldı: @{user_info.username}")
    except Exception as e:
        print(f"❌ Session hatası: {str(e)}")
        print("🔧 Çözüm: python session_creator.py komutunu çalıştırın")
        exit(1)
    
    total_processed_count = 0
    total_skipped_count = 0
    
    # Her hesap için postları işle
    for username in target_usernames:
        try:
            print(f"\n🔍 {username} hesabı işleniyor...")
            
            # Hesap ID'sini al
            try:
                target_id = cl.user_id_from_username(username)
                print(f"   📱 Hesap ID bulundu: {target_id}")
            except Exception as e:
                print(f"   ❌ Hesap bulunamadı veya erişim engeli: {username} - {str(e)}")
                continue
            
            # Hesap bilgilerini kontrol et
            try:
                user_info = cl.user_info(target_id)
                print(f"   👤 Hesap adı: {user_info.full_name}")
                print(f"   🔒 Private hesap: {'Evet' if user_info.is_private else 'Hayır'}")
                print(f"   📊 Post sayısı: {user_info.media_count}")
                
                if user_info.is_private:
                    print(f"   ⚠️ {username} private hesap, atlanıyor...")
                    continue
                    
                if user_info.media_count == 0:
                    print(f"   ⚠️ {username} hesabında post yok, atlanıyor...")
                    continue
                    
            except Exception as e:
                print(f"   ⚠️ Hesap bilgileri alınamadı: {str(e)}")
            
            # Postları çek - Doğru yöntemle
            posts = []
            try:
                print(f"   🔄 user_medias çağrılıyor...")
                posts = cl.user_medias(target_id, amount=post_limit)
                print(f"   📝 user_medias ile {len(posts)} post bulundu")
                
                # İlk postun detaylarını göster (debug mode'da)
                if posts and DEBUG_MODE:
                    first_post = posts[0]
                    print(f"   🔍 İlk post bilgileri:")
                    print(f"       - Code: {first_post.code if hasattr(first_post, 'code') else 'YOK'}")
                    print(f"       - Media Type: {first_post.media_type if hasattr(first_post, 'media_type') else 'YOK'}")
                    print(f"       - Taken At: {first_post.taken_at if hasattr(first_post, 'taken_at') else 'YOK'}")
                    print(f"       - Caption: {first_post.caption_text[:50] if hasattr(first_post, 'caption_text') and first_post.caption_text else 'YOK'}...")
                    
            except Exception as e:
                print(f"   ⚠️ user_medias hatası: {str(e)}")
                print(f"   📋 Hata türü: {type(e).__name__}")
                import traceback
                print(f"   📋 Hata detayı:\n{traceback.format_exc()}")
                
                try:
                    print(f"   🔄 user_medias_paginated deneniliyor...")
                    posts, end_cursor = cl.user_medias_paginated(target_id, amount=post_limit)
                    print(f"   📝 user_medias_paginated ile {len(posts)} post bulundu")
                except Exception as e2:
                    print(f"   ⚠️ user_medias_paginated hatası: {str(e2)}")
                    try:
                        print(f"   🔄 Daha az post (5) ile deneniyor...")
                        posts = cl.user_medias(target_id, amount=5)
                        print(f"   📝 user_medias (5 post) ile {len(posts)} post bulundu")
                    except Exception as e3:
                        print(f"   ❌ Tüm yöntemler başarısız: {str(e3)}")
                        continue
            
            if not posts:
                print(f"   ⚠️ {username} için post listesi boş")
                continue
            
            processed_count = 0
            skipped_count = 0
            
            for media in posts:
                try:
                    # Medya objesinin geçerli olup olmadığını kontrol et
                    if not hasattr(media, 'code') or not media.code:
                        print(f"   ⚠️ Geçersiz medya objesi atlanıyor")
                        continue
                    
                    # Post linki oluştur
                    post_link = f"https://www.instagram.com/p/{media.code}/"
                    
                    # Zaten var mı kontrol et
                    if check_post_exists(supabase, post_link):
                        print(f"Post zaten mevcut, atlanıyor: {post_link}")
                        skipped_count += 1
                        continue
                    
                    print(f"İşleniyor: {post_link}")
                    
                    # Resimleri işle ve yükle
                    image_links = process_media_images(media)
                    
                    # Medya bilgilerini güvenli şekilde al
                    try:
                        user_full_name = media.user.full_name if hasattr(media, 'user') and hasattr(media.user, 'full_name') else "Bilinmeyen"
                        user_username = media.user.username if hasattr(media, 'user') and hasattr(media.user, 'username') else username
                        caption_text = media.caption_text if hasattr(media, 'caption_text') else ""
                        taken_at = media.taken_at if hasattr(media, 'taken_at') else datetime.now()
                    except Exception as attr_error:
                        print(f"   ⚠️ Medya attribute hatası: {str(attr_error)}")
                        user_full_name = "Bilinmeyen"
                        user_username = username
                        caption_text = ""
                        taken_at = datetime.now()
                    
                    # Rastgele saat/dakika ekle (postun gerçek saatine)
                    try:
                        random_minutes = random.randint(0, 59)
                        random_seconds = random.randint(0, 59)
                        modified_time = taken_at.replace(minute=random_minutes, second=random_seconds)
                    except Exception:
                        modified_time = datetime.now()
                    
                    # Post verisini hazırla
                    post_data = {
                        'name': user_full_name,
                        'user_name': user_username,
                        'time': modified_time.isoformat(),
                        'description': caption_text,
                        'image_links': {"links": image_links},
                        'post_link': post_link
                    }
                    
                    # Veritabanına ekle
                    result = insert_post_to_supabase(supabase, post_data)
                    
                    if result:
                        print(f"✅ Post başarıyla eklendi: {post_link}")
                        print(f"   📷 {len(image_links)} resim yüklendi")
                        processed_count += 1
                    else:
                        print(f"❌ Post eklenemedi: {post_link}")
                    
                    # Rate limiting için bekleme
                    time.sleep(DELAY_BETWEEN_POSTS)
                    
                except Exception as e:
                    print(f"   ⚠️ Post işleme hatası: {str(e)}")
                    continue
            
            print(f"📊 {username} hesabı tamamlandı:")
            print(f"   ✅ İşlenen postlar: {processed_count}")
            print(f"   ⏭️ Atlanan postlar: {skipped_count}")
            
            total_processed_count += processed_count
            total_skipped_count += skipped_count
            
            # Hesaplar arası bekleme (Instagram rate limit için)
            print(f"   ⏳ {DELAY_BETWEEN_ACCOUNTS} saniye bekleniyor...")
            time.sleep(DELAY_BETWEEN_ACCOUNTS)
            
        except Exception as e:
            print(f"❌ {username} hesabı işlenirken genel hata: {str(e)}")
            print(f"   🔄 Sonraki hesaba geçiliyor...")
            time.sleep(3)
            continue
    
    print(f"\n📊 Genel İşlem Özeti:")
    print(f"   ✅ Toplam işlenen postlar: {total_processed_count}")
    print(f"   ⏭️ Toplam atlanan postlar: {total_skipped_count}")
    print(f"   📝 Toplam kontrol edilen post: {total_processed_count + total_skipped_count}")
    print(f"   👥 İşlenen hesap sayısı: {len(target_usernames)}")

if __name__ == "__main__":
    print("🚀 Instagram postları Supabase'e aktarılıyor...")
    process_instagram_posts()