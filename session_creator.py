#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Instagram Session Creator
Bu script Instagram hesabınızla giriş yaparak session.json dosyasını oluşturur.
Bu dosya main.py tarafından kullanılarak Instagram API'ye erişim sağlanır.
"""

from instagrapi import Client
import json
import sys
import getpass

def create_instagram_session():
    """Instagram session oluşturur ve session.json dosyasına kaydeder"""
    
    print("📱 Instagram Session Oluşturucu")
    print("=" * 40)
    print()
    
    # Instagram Client'ı başlat
    cl = Client()
    
    # Kullanıcı bilgilerini al
    try:
        print("🔐 Instagram hesap bilgilerinizi girin:")
        print("⚠️  Bu bilgiler sadece session oluşturmak için kullanılır")
        print("⚠️  Bilgileriniz hiçbir yerde saklanmaz\n")
        
        username = input("👤 Kullanıcı adı: ").strip()
        if not username:
            print("❌ Kullanıcı adı boş olamaz!")
            return False
            
        password = getpass.getpass("🔑 Şifre: ")
        if not password:
            print("❌ Şifre boş olamaz!")
            return False
            
    except KeyboardInterrupt:
        print("\n\n❌ İşlem iptal edildi!")
        return False
    
    print("\n🔄 Instagram'a giriş yapılıyor...")
    
    try:
        # Instagram'a giriş yap
        cl.login(username, password)
        print("✅ Giriş başarılı!")
        
        # Session ayarlarını al
        settings = cl.get_settings()
        
        # session.json dosyasına kaydet
        with open('session.json', 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
        
        print("💾 Session session.json dosyasına kaydedildi!")
        
        # Hesap bilgilerini göster
        user_info = cl.user_info(cl.user_id)
        print(f"\n📊 Hesap Bilgileri:")
        print(f"   👤 Ad: {user_info.full_name}")
        print(f"   📱 Kullanıcı: @{user_info.username}")
        print(f"   📸 Post sayısı: {user_info.media_count}")
        print(f"   👥 Takipçi: {user_info.follower_count}")
        print(f"   🔗 Takip edilen: {user_info.following_count}")
        
        print(f"\n✅ Session başarıyla oluşturuldu!")
        print(f"📁 Dosya konumu: session.json")
        print(f"🚀 Artık main.py dosyasını çalıştırabilirsiniz!")
        
        return True
        
    except Exception as e:
        print(f"❌ Giriş hatası: {str(e)}")
        print("\n🔧 Olası çözümler:")
        print("   • Kullanıcı adı ve şifreyi kontrol edin")
        print("   • 2FA aktifse app password kullanın")
        print("   • Hesabınız askıya alınmış olabilir")
        print("   • Instagram'dan geçici olarak engellenmiş olabilirsiniz")
        print("   • İnternet bağlantınızı kontrol edin")
        return False

def test_existing_session():
    """Mevcut session.json dosyasını test eder"""
    
    print("\n🧪 Mevcut session test ediliyor...")
    
    try:
        cl = Client()
        cl.load_settings("session.json")
        
        # Session'ı test et
        user_info = cl.user_info(cl.user_id)
        print(f"✅ Session geçerli!")
        print(f"   👤 Giriş yapılan hesap: @{user_info.username}")
        print(f"   📱 Hesap adı: {user_info.full_name}")
        return True
        
    except FileNotFoundError:
        print("❌ session.json dosyası bulunamadı!")
        return False
    except Exception as e:
        print(f"❌ Session geçersiz: {str(e)}")
        return False

def main():
    """Ana fonksiyon"""
    
    print("🎯 Instagram Session Yöneticisi")
    print("=" * 50)
    
    # Önce mevcut session'ı kontrol et
    if test_existing_session():
        print("\n🤔 Mevcut session geçerli. Yeni session oluşturmak istiyor musunuz?")
        choice = input("   Yeni session oluştur? (y/N): ").strip().lower()
        
        if choice not in ['y', 'yes', 'evet', 'e']:
            print("✨ Mevcut session kullanılacak!")
            return
    
    # Yeni session oluştur
    print("\n" + "="*50)
    success = create_instagram_session()
    
    if success:
        print("\n" + "="*50)
        print("🎉 İşlem tamamlandı!")
        print("📝 Artık main.py dosyasını çalıştırabilirsiniz:")
        print("   python main.py")
    else:
        print("\n" + "="*50)
        print("💔 Session oluşturulamadı!")
        print("🔄 Lütfen tekrar deneyin veya farklı hesap kullanın")
        sys.exit(1)

if __name__ == "__main__":
    main()
