# AI Research Paper Crawler

Yapay zeka ve makine öğrenimi araştırma makalelerini otomatik olarak toplayan ve indiren profesyonel bir web crawler. ArXiv, Semantic Scholar ve diğer akademik kaynaklardan PDF'leri toplar.

## Özellikler

- **Çoklu Kaynak Desteği**: arXiv, Semantic Scholar ve özel web siteleri
- **Etik Crawling**: Rate limiting, robots.txt kontrolü, user-agent tanımlama
- **Akıllı İndirme**: Hash tabanlı duplikasyon kontrolü, PDF doğrulama
- **Kapsamlı Hata Yönetimi**: Otomatik yeniden deneme, exponential backoff
- **Metadata Yönetimi**: Yazar, başlık, yıl bilgilerini koruma
- **Loglama**: Detaylı log dosyaları ile işlem takibi

## Kurulum

### 1. Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

### 2. Dizin Yapısını Oluşturun

```bash
mkdir -p ai_papers logs cache
```

### 3. Yapılandırma (İsteğe Bağlı)

`config.py` dosyasını düzenleyerek ayarları özelleştirin:

```python
# API anahtarlarınızı ekleyin
SEMANTIC_SCHOLAR_API_KEY = "your_api_key_here"

# Çıktı dizinini değiştirin
OUTPUT_DIR = "my_papers"

# Rate limiting ayarlarını düzenleyin
RATE_LIMIT_RPS = 0.5
```

## Kullanım

### Temel Kullanım

```python
from ai_research_crawler import AIResearchCrawler

# Crawler'ı başlat
crawler = AIResearchCrawler(output_dir="ai_papers")

# Arama yap ve indir
crawler.search_and_download(
    query="deep learning",
    max_results_per_source=20,
    sources=['arxiv', 'semantic_scholar']
)
```

### Örnek Scriptleri Çalıştırma

```bash
# Temel örnek
python example.py

# Veya spesifik bir fonksiyonu çağır
python -c "from example import example_1_basic_search; example_1_basic_search()"
```

### Doğrudan Çalıştırma

```bash
python ai_research_crawler.py
```

## Kullanım Örnekleri

### Örnek 1: Basit Arama

```python
crawler = AIResearchCrawler(output_dir="papers")
crawler.search_and_download(
    query="neural networks",
    max_results_per_source=10,
    sources=['arxiv']
)
```

### Örnek 2: Çoklu Konu Araması

```python
topics = [
    "transformer models",
    "computer vision",
    "reinforcement learning"
]

for topic in topics:
    crawler.search_and_download(
        query=topic,
        max_results_per_source=15
    )
```

### Örnek 3: Spesifik Kategori

```python
# Sadece Computer Vision makaleleri
papers = crawler.arxiv_crawler.search(
    query="attention mechanism",
    category='cs.CV',
    max_results=20
)
```

### Örnek 4: Özel URL Tarama

```python
crawler.crawl_custom_url(
    url="https://university.edu/research/papers",
    filter_keywords=["AI", "machine learning"]
)
```

## ArXiv Kategorileri

- `cs.AI` - Artificial Intelligence
- `cs.LG` - Machine Learning
- `cs.CV` - Computer Vision
- `cs.CL` - Computation and Language (NLP)
- `cs.NE` - Neural and Evolutionary Computing
- `stat.ML` - Machine Learning (Statistics)

## API Anahtarları

### Semantic Scholar API

1. https://www.semanticscholar.org/product/api adresine gidin
2. Ücretsiz API anahtarı alın
3. `config.py` dosyasına ekleyin:

```python
SEMANTIC_SCHOLAR_API_KEY = "your_key_here"
```

## Proje Yapısı

```
ai-crawler/
├── ai_research_crawler.py    # Ana crawler implementasyonu
├── config.py                  # Yapılandırma dosyası
├── example.py                 # Kullanım örnekleri
├── requirements.txt           # Python bağımlılıkları
├── README.md                  # Dokümantasyon
├── ai_papers/                 # İndirilen PDF'ler
│   └── downloaded_hashes.json # Duplikasyon kontrolü
├── logs/                      # Log dosyaları
│   └── crawler.log
└── cache/                     # Önbellek (gelecek özellik)
```

## Önemli Notlar

### Etik Kullanım

1. **Rate Limiting**: Her kaynak için uygun bekleme süreleri kullanın
   - arXiv: En az 3 saniye
   - Semantic Scholar: 1 istek/saniye
   - Özel siteler: 1-2 saniye

2. **robots.txt**: Crawler otomatik olarak kontrol eder

3. **User Agent**: Crawler kendini tanımlar

4. **Yük**: Sunuculara aşırı yük bindirmeyin

### Rate Limiting Kuralları

```python
# Koruyucu ayarlar
ARXIV_DELAY_SECONDS = 3.0      # arXiv zorunlu
RATE_LIMIT_RPS = 0.5            # Genel limit
```

### Dosya İsimlendirme

İndirilen PDF'ler şu formatta isimlendirilir:

```
Author_Year_Title_arxiv_ID.pdf
Author_Year_Title_doi_DOI.pdf
Author_Year_Title.pdf
```

### Duplikasyon Kontrolü

Aynı dosya tekrar indirilmez. Hash değerleri `downloaded_hashes.json` dosyasında tutulur.

## Sorun Giderme

### Hata: "ModuleNotFoundError"

```bash
pip install -r requirements.txt
```

### Hata: "Permission denied"

```bash
chmod +x ai_research_crawler.py
chmod +x example.py
```

### Hata: "Rate limit exceeded"

`config.py` dosyasında `RATE_LIMIT_RPS` değerini azaltın:

```python
RATE_LIMIT_RPS = 0.3  # Daha yavaş
```

### PDF İndirmiyor

1. İnternet bağlantınızı kontrol edin
2. Logs dizinindeki `crawler.log` dosyasını inceleyin
3. API anahtarlarınızı kontrol edin

## Gelişmiş Özellikler

### Paralel İndirme (Planlanan)

```python
from concurrent.futures import ThreadPoolExecutor

# Çoklu thread ile indirme
```

### Önbellekleme (Planlanan)

```python
# Arama sonuçlarını önbelleğe alma
```

### Metadata Çıkarma (Planlanan)

```python
# PDF'lerden metadata okuma
```

## Lisans

Bu proje eğitim amaçlıdır. Akademik araştırmalarda kullanılabilir.

## Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing`)
3. Commit yapın (`git commit -m 'Add amazing feature'`)
4. Push yapın (`git push origin feature/amazing`)
5. Pull Request açın

## İletişim

Sorularınız için:
- GitHub Issues
- Email: your.email@example.com

## Teşekkürler

- arXiv API
- Semantic Scholar API
- BeautifulSoup
- Requests library

---

**Not**: Bu crawler'ı kullanırken akademik etik kurallarına uyun. Telif hakkı olan materyalleri izinsiz paylaşmayın.
