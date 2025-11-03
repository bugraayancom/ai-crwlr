# 📝 Not Alma Özelliği - Kullanım Kılavuzu

## ✨ Yeni Özellikler

Not alma sistemi başarıyla eklendi! Artık makalelerden ve özetlerden istediğiniz kısımları seçip not alabilirsiniz.

## 🎯 Özellik Listesi

### 1. **Metin Seçerek Not Alma**
- Özet metninden istediğiniz kısmı seçin
- Otomatik olarak "Not Ekle" butonu çıkar
- Seçtiğiniz metin otomatik olarak kaydedilir

### 2. **Manuel Not Ekleme**
- "Yeni Not Ekle" butonuna tıklayın
- Makale hakkında serbest not yazın
- Kategori ve renk seçebilirsiniz

### 3. **Kategorilere Ayırma**
- 📊 Metodoloji
- 📈 Sonuçlar
- 💡 Önemli Bulgu
- ❓ Soru / Araştırılacak
- ⭐ İlginç
- 📝 Özet

### 4. **Renk Kodlama**
- 🟡 Sarı (Varsayılan)
- 🟢 Yeşil
- 🔵 Mavi
- 🔴 Kırmızı

### 5. **Notları Yönetme**
- Tüm notlarınızı "Notlarım" sayfasında görün
- Kategori ve kaynağa göre filtreleyin
- Notlarda arama yapın
- Tarihe göre sıralayın
- İstemediğiniz notları silin

## 📁 Dosya Yapısı

```
ai-crawler/
├── notes_manager.py              # Not yönetim sistemi
├── web_app.py                    # Güncellenmiş (API endpoints)
├── ai_papers/
│   └── notes.json               # Notlar burada saklanır (JSON)
└── templates/
    ├── index.html               # Ana sayfa (Notlarım linki eklendi)
    ├── paper.html               # Makale sayfası (Not alma eklendi)
    └── notes.html               # Notları listeleme sayfası (YENİ)
```

## 🚀 Kullanım

### Adım 1: Web Uygulamasını Başlatın

```bash
cd /Users/mac/ai-crawler
source venv/bin/activate
python web_app.py
```

### Adım 2: Tarayıcınızda Açın

```
http://localhost:5001
```

### Adım 3: Bir Makaleye Git

- Ana sayfadan bir makale seçin
- Makale detay sayfası açılır

### Adım 4: Not Alın

**Seçenek A: Metin Seçerek**
1. Özet metninden istediğiniz kısmı mouse ile seçin
2. Çıkan "📝 Not Ekle" butonuna tıklayın
3. Notunuzu yazın
4. Kategori ve renk seçin (opsiyonel)
5. "💾 Kaydet" butonuna tıklayın

**Seçenek B: Manuel Not**
1. "➕ Yeni Not Ekle" butonuna tıklayın
2. Notunuzu yazın
3. Kaydedin

### Adım 5: Notlarınızı Görüntüleyin

- Üst menüden "📝 Notlarım" linkine tıklayın
- Tüm notlarınız burada listelenir
- Filtreleme ve arama yapabilirsiniz

## 🎨 Ekran Görüntüleri (Özellikler)

### Makale Sayfasında Not Alma
- ✅ Metin seçince otomatik toolbar çıkar
- ✅ Güzel tasarımlı popup form
- ✅ Seçilen metin otomatik gösterilir
- ✅ Kategoriler ve renkler

### Notlar Sayfası
- ✅ Modern kart tasarımı
- ✅ Renk kodlu notlar
- ✅ Arama ve filtreleme
- ✅ İstatistikler
- ✅ Makaleye hızlı geçiş

## 🔧 API Endpoints

### GET /notes
Tüm notları veya belirli bir makaleye ait notları getir
```
GET /notes?paper=makale.pdf
```

### POST /notes
Yeni not ekle
```json
{
  "paper_filename": "makale.pdf",
  "note_text": "Bu çok önemli bir bulgu!",
  "selected_text": "Seçilen metin...",
  "source_type": "summary",
  "category": "Metodoloji",
  "color": "yellow"
}
```

### DELETE /notes/{note_id}
Notu sil
```
DELETE /notes/abc-123-def
```

### GET /notes/search?q=query
Notlarda ara
```
GET /notes/search?q=transformer
```

### GET /notes/stats
Not istatistiklerini getir

## 💾 Veri Saklama

Notlar `ai_papers/notes.json` dosyasında JSON formatında saklanır:

```json
[
  {
    "id": "unique-id",
    "paper_filename": "paper.pdf",
    "note_text": "Kullanıcı notu",
    "selected_text": "Seçilen metin",
    "source_type": "summary",
    "category": "Metodoloji",
    "color": "yellow",
    "created_at": "2025-01-15T10:30:00",
    "updated_at": "2025-01-15T10:30:00"
  }
]
```

## 🎯 Kullanım Senaryoları

### 1. Literatür Taraması
- Önemli bulguları hızlıca not alın
- Kategorilere ayırarak organize edin
- Daha sonra hepsini bir arada görün

### 2. Tez Yazımı
- Alıntı yapmak istediğiniz kısımları seçin
- Her bölüm için ayrı kategori kullanın
- Referansları kolayca bulun

### 3. Araştırma Projeleri
- Metodoloji notları alın
- Sonuçları karşılaştırın
- Sorular ve gelecek çalışmalar için not tutun

## 🔐 Güvenlik

- Notlar lokal olarak saklanır
- Sadece sizin erişiminizde
- JSON dosyası kolayca yedeklenebilir

## 📊 İstatistikler

Notlar sayfasında:
- Toplam not sayısı
- Notlu makale sayısı
- Kategori dağılımı
- Kaynak tipi dağılımı

## 🎓 İpuçları

1. **Renkleri Etkili Kullanın**
   - 🟡 Sarı: Genel önemli notlar
   - 🟢 Yeşil: Olumlu bulgular, başarılı metodlar
   - 🔵 Mavi: Bilgi, tanımlar
   - 🔴 Kırmızı: Kritik, dikkat edilmesi gerekenler

2. **Kategoriler**
   - Her tür not için uygun kategori seçin
   - Daha sonra filtrelemeyi kolaylaştırır

3. **Kısa ve Öz Yazın**
   - Notlar özlü olsun
   - Seçili metin zaten kaydediliyor

4. **Düzenli Temizlik**
   - Gereksiz notları silin
   - Notları düzenli tutun

## 🚀 Gelecek İyileştirmeler

- [ ] Not düzenleme özelliği
- [ ] Notları export etme (PDF, Word)
- [ ] Not etiketleri
- [ ] Notlar arası bağlantılar
- [ ] Görsel notlar (screenshot)
- [ ] Ortak notlar (paylaşım)

## ✅ Test Listesi

- [x] Not ekleme çalışıyor
- [x] Not silme çalışıyor
- [x] Metin seçme çalışıyor
- [x] Filtreleme çalışıyor
- [x] Arama çalışıyor
- [x] Kategoriler çalışıyor
- [x] Renkler çalışıyor
- [x] Responsive tasarım
- [x] API endpoints çalışıyor
- [x] JSON kaydetme çalışıyor

## 📞 Destek

Sorun yaşarsanız:
1. `ai_papers/notes.json` dosyasını kontrol edin
2. Tarayıcı konsolunu kontrol edin (F12)
3. `logs/crawler.log` dosyasına bakın

---

## 🎉 Özet

✅ **Tam fonksiyonel not alma sistemi hazır!**

- Metin seçerek not alma
- Manuel not ekleme
- Kategorilere ayırma
- Renk kodlama
- Arama ve filtreleme
- İstatistikler
- Modern ve kullanıcı dostu arayüz

**Hemen kullanmaya başlayın!** 🚀
