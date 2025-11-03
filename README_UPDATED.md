# AI Research Paper Crawler with Turkish Summarization

Yapay zeka ve makine öğrenimi araştırma makalelerini otomatik olarak toplayan, indiren ve **OpenAI GPT ile Türkçe özetleyen** profesyonel bir web crawler.

## 🎯 Yeni Özellikler

✅ **OpenAI GPT Entegrasyonu** - Makaleleri Türkçe özetleme
✅ **Web Arayüzü** - Flask tabanlı kullanıcı dostu arayüz
✅ **PDF Metin Çıkarma** - Otomatik PDF text extraction
✅ **Akıllı Özetleme** - Basit örneklerle zenginleştirilmiş özetler
✅ **Çoklu Kaynak** - arXiv, Semantic Scholar desteği

## 📋 Özellikler

### Temel Özellikler
- **Çoklu Kaynak Desteği**: arXiv, Semantic Scholar
- **Etik Crawling**: Rate limiting, robots.txt kontrolü
- **Akıllı İndirme**: Hash tabanlı duplikasyon kontrolü
- **Kapsamlı Hata Yönetimi**: Otomatik retry mekanizması

### Yeni: Özetleme Özellikleri
- **Türkçe Özetler**: GPT-4o-mini ile otomatik özetleme
- **Yapılandırılmış Format**:
  - 📋 Genel Bakış
  - 🎯 Ana Katkılar
  - 🔬 Yöntem
  - 💡 Pratik Örnek
  - 📊 Sonuçlar
  - 🔑 Anahtar Kavramlar
  - 💭 Değerlendirme
  - 🚀 Gelecek Çalışmalar
- **Basit Örnekler**: Teknik terimleri günlük hayat örnekleriyle açıklama
- **Maliyet Kontrolü**: İlk 20 sayfa ile sınırlı extraction

### Web Arayüzü
- 🖥️ Modern, responsive tasarım
- 📊 Anlık istatistikler
- 🔍 Kolay arama ve filtreleme
- 📄 Makale görüntüleme ve okuma
- ⚡ Anlık özet oluşturma
- 📥 PDF indirme

## 🚀 Hızlı Başlangıç

### 1. Kurulum

```bash
# Bağımlılıkları yükle
pip install -r requirements.txt

# Veya virtual environment ile
source venv/bin/activate
pip install -r requirements.txt
```

### 2. API Anahtarını Ayarla

`config.py` dosyasını açın ve OpenAI API anahtarınızı girin:

```python
OPENAI_API_KEY = "sk-your-api-key-here"
```

**API Anahtarı Alma:**
- OpenAI: https://platform.openai.com/api-keys
- Ücretsiz kullanım: $5 başlangıç kredisi

### 3. Web Arayüzünü Başlat

```bash
./START_WEB_APP.sh
```

Tarayıcınızda açın: http://localhost:5000

## 📖 Kullanım Örnekleri

### Web Arayüzü ile Kullanım

1. **Makale Arama**:
   - Ana sayfada arama formunu doldurun
   - Örn: "deep learning", "transformer models"
   - Kaynak seçin: arXiv, Semantic Scholar
   - "Aramayı Başlat" butonuna tıklayın

2. **Makaleleri Görüntüleme**:
   - İndirilen makaleler kartlar halinde görünür
   - "Görüntüle" ile detaylara gidin
   - Türkçe özeti okuyun
   - PDF'i indirin

3. **Özet Oluşturma**:
   - Özeti olmayan bir makale için "Özetle" butonuna tıklayın
   - Birkaç saniye içinde Türkçe özet oluşturulur

### Komut Satırı ile Kullanım

#### Örnek 1: Temel Arama ve Özetleme

```python
from crawler_with_summarizer import EnhancedAIResearchCrawler
import config

# Crawler başlat
crawler = EnhancedAIResearchCrawler(
    output_dir="ai_papers",
    openai_api_key=config.OPENAI_API_KEY,
    summarize=True  # Otomatik özetleme aktif
)

# Ara ve indir (otomatik özetlenecek)
crawler.search_and_download(
    query="transformer models",
    max_results_per_source=5,
    sources=['arxiv']
)
```

#### Örnek 2: Mevcut PDF'i Özetle

```python
# Daha önce indirilmiş bir PDF'i özetle
crawler.summarize_existing_pdf("ai_papers/makale.pdf")
```

#### Örnek 3: Test Scripti

```bash
# Tek bir makalede test et
python test_summarization.py
```

## 📁 Proje Yapısı

```
ai-crawler/
├── ai_research_crawler.py         # Ana crawler (temel)
├── crawler_with_summarizer.py     # Özetleme özellikli crawler
├── pdf_extractor.py                # PDF text çıkarma
├── paper_summarizer.py             # OpenAI GPT özetleme
├── web_app.py                      # Flask web arayüzü
├── config.py                       # Yapılandırma (API keys)
├── requirements.txt                # Python bağımlılıkları
├── START_WEB_APP.sh               # Web arayüzü başlatıcı
├── test_summarization.py          # Test scripti
├── example.py                      # Kullanım örnekleri
│
├── templates/                      # Flask HTML şablonları
│   ├── index.html                 # Ana sayfa
│   └── paper.html                 # Makale detay sayfası
│
├── ai_papers/                      # İndirilen makaleler
│   ├── *.pdf                      # PDF dosyaları
│   └── summaries/                 # Özetler
│       ├── *_OZET.md             # Türkçe özetler
│       └── *_INFO.txt            # Makale bilgileri
│
├── logs/                           # Log dosyaları
└── cache/                          # Önbellek
```

## 💰 Maliyet Bilgisi

### OpenAI API Maliyetleri (GPT-4o-mini)

- **Input**: $0.15 / 1M token (~$0.00015 / 1K token)
- **Output**: $0.60 / 1M token (~$0.0006 / 1K token)

### Örnek Maliyet Hesabı

Bir makale (20 sayfa ≈ 25,000 karakter):
- Input tokens: ~6,250 token
- Output tokens: ~1,000 token (özet)
- **Toplam maliyet**: ~$0.001 - $0.002 (makale başına)

**100 makale özetlemek**: ~$0.10 - $0.20

## ⚙️ Yapılandırma

### config.py Ayarları

```python
# API Keys
OPENAI_API_KEY = "your-key-here"
SEMANTIC_SCHOLAR_API_KEY = None  # Opsiyonel

# OpenAI Ayarları
OPENAI_MODEL = "gpt-4o-mini"      # Model seçimi
OPENAI_MAX_TOKENS = 4000          # Maksimum özet uzunluğu
OPENAI_TEMPERATURE = 0.3          # Yaratıcılık (0-1)
SUMMARIZE_PDFS = True             # Otomatik özetleme

# Rate Limiting
RATE_LIMIT_RPS = 0.5              # İstek/saniye
ARXIV_DELAY_SECONDS = 3.0         # arXiv için zorunlu

# Output
OUTPUT_DIR = "ai_papers"          # Çıktı klasörü
```

## 🔧 Gelişmiş Kullanım

### Özel Özet Formatı

`paper_summarizer.py` içindeki prompt'u düzenleyebilirsiniz:

```python
def _create_prompt(self, text: str, metadata: dict = None) -> str:
    # Kendi özet formatınızı ekleyin
    prompt = f"""
    Kendi özel formatınız...
    """
    return prompt
```

### Farklı GPT Modelleri

```python
# config.py
OPENAI_MODEL = "gpt-4"           # Daha kaliteli (daha pahalı)
OPENAI_MODEL = "gpt-4o-mini"     # Ekonomik (önerilen)
OPENAI_MODEL = "gpt-3.5-turbo"   # En ucuz
```

## 📊 Web Arayüzü Özellikleri

### Ana Sayfa
- 📈 İstatistikler: Toplam makale, özet, boyut
- 🔍 Arama formu: Query, kaynak, adet seçimi
- 📚 Makale listesi: Grid görünüm
- ⚡ Anlık durum takibi

### Makale Detay Sayfası
- 📄 Makale bilgileri
- 📝 Türkçe özet (markdown formatında)
- 💾 PDF indirme
- ⚡ Özet oluşturma (yoksa)

## 🐛 Sorun Giderme

### "OpenAI API key not provided"

```python
# config.py dosyasında:
OPENAI_API_KEY = "sk-your-actual-key-here"
```

### "Could not extract text from PDF"

Bazı PDF'ler şifreli veya taranmış görüntü olabilir. OCR gerektirir.

### "Rate limit exceeded"

arXiv için en az 3 saniye bekleyin:

```python
ARXIV_DELAY_SECONDS = 3.0
```

### Web arayüzü başlamıyor

```bash
# Port kullanımda olabilir
lsof -i :5000
kill -9 <PID>

# Veya farklı port kullanın
# web_app.py içinde:
app.run(debug=True, host='0.0.0.0', port=8000)
```

## 📚 Örnek Özetler

Sistemin oluşturduğu örnek bir özet:

```markdown
## 📋 Genel Bakış
Bu makalede, büyük dil modellerinin (LLM'ler) liste işleme
görevlerindeki mekanizmaları incelenmektedir...

## 💡 Pratik Örnek
Günlük hayatta bir markette meyve ve sebzeleri ayırmak
istediğinizi düşünün...

## 🔑 Anahtar Kavramlar
- **Büyük Dil Modelleri (LLM)**: Metinleri anlamak ve
  üretmek için eğitilmiş yapay zeka sistemleri...
```

## 🎓 ArXiv Kategorileri

```python
'cs.AI'   # Artificial Intelligence
'cs.LG'   # Machine Learning
'cs.CV'   # Computer Vision
'cs.CL'   # Natural Language Processing
'cs.NE'   # Neural and Evolutionary Computing
'stat.ML' # Machine Learning (Statistics)
```

## 🤝 Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun
3. Commit yapın
4. Pull Request gönderin

## 📝 Lisans

Bu proje eğitim amaçlıdır. Akademik araştırmalarda kullanılabilir.

## ⚠️ Önemli Notlar

1. **API Kullanımı**: OpenAI API kullanımı ücretlidir
2. **Etik Kullanım**: Rate limiting kurallarına uyun
3. **Telif Hakkı**: İndirilen makaleler sadece kişisel kullanım için
4. **Doğruluk**: Özetler otomatik oluşturulur, kontrol edin

## 🌟 Özellikler Geliyor

- [ ] Anthropic Claude entegrasyonu
- [ ] PDF OCR desteği
- [ ] Çoklu dil desteği (İngilizce özetler)
- [ ] Veritabanı entegrasyonu
- [ ] Karşılaştırmalı analiz
- [ ] Export özellikleri (Word, PDF)

## 📞 İletişim

Sorularınız için:
- GitHub Issues
- Email: your.email@example.com

---

**Başarılı kullanımlar!** 🚀
