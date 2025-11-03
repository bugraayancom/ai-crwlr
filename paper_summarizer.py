#!/usr/bin/env python3
"""
Paper Summarizer using OpenAI API
Creates Turkish summaries with simple examples
"""

import logging
from pathlib import Path
from typing import Optional
from openai import OpenAI
import config

logger = logging.getLogger(__name__)


class PaperSummarizer:
    """Summarize research papers using OpenAI API"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize summarizer

        Args:
            api_key: OpenAI API key (uses config.OPENAI_API_KEY if not provided)
        """
        self.api_key = api_key or config.OPENAI_API_KEY

        if not self.api_key:
            raise ValueError(
                "OpenAI API key not provided. "
                "Set OPENAI_API_KEY in config.py or pass it to the constructor"
            )

        self.client = OpenAI(api_key=self.api_key)
        self.model = config.OPENAI_MODEL
        self.max_tokens = config.OPENAI_MAX_TOKENS
        self.temperature = config.OPENAI_TEMPERATURE

    def summarize_paper(self, text: str, paper_metadata: dict = None) -> str:
        """
        Create Turkish summary with examples

        Args:
            text: Extracted text from PDF
            paper_metadata: Optional metadata about the paper

        Returns:
            Turkish summary in markdown format
        """
        try:
            logger.info("Creating Turkish summary using OpenAI...")

            # Truncate text if too long (to fit in context)
            max_chars = 60000  # Approximately 15000 tokens (daha fazla içerik)
            if len(text) > max_chars:
                logger.warning(f"Text too long ({len(text)} chars), truncating to {max_chars}")
                text = text[:max_chars] + "\n\n[Text truncated...]"

            # Create prompt
            prompt = self._create_prompt(text, paper_metadata)

            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Sen akademik makaleleri özetleyen bir uzmansın. "
                            "Türkçe olarak kapsamlı, anlaşılır özetler oluşturuyorsun. "
                            "Teknik terimleri basit örneklerle açıklıyorsun."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            summary = response.choices[0].message.content

            logger.info(f"Summary created successfully ({len(summary)} characters)")
            return summary

        except Exception as e:
            logger.error(f"Error creating summary: {e}")
            return None

    def _create_prompt(self, text: str, metadata: dict = None) -> str:
        """Create prompt for OpenAI"""

        metadata_str = ""
        if metadata:
            if metadata.get('title'):
                metadata_str += f"Başlık: {metadata['title']}\n"
            if metadata.get('authors'):
                authors = ", ".join(metadata['authors'][:3])
                metadata_str += f"Yazarlar: {authors}\n"
            if metadata.get('year'):
                metadata_str += f"Yıl: {metadata['year']}\n"

        prompt = f"""Aşağıdaki akademik makaleyi ÇOK DETAYLI bir şekilde Türkçe olarak özetle. Her bölümü kapsamlı açıkla.

{metadata_str}

# KAPSAMLI ÖZET FORMATI

## 📋 Genel Bakış
- Makalenin konusu, bağlamı ve motivasyonu (5-8 cümle)
- Araştırmanın ana sorusu ve hipotezi
- Çalışmanın literatürdeki yeri

## 🎯 Ana Katkılar ve Yenilikler
- Çalışmanın bilime katkıları (detaylı, 8-12 madde)
- Daha önce yapılmamış olan yenilikler
- Diğer çalışmalardan farkları
- Kullanılan yeni yaklaşımlar

## 🔬 Metodoloji ve Teknik Detaylar
- Kullanılan yöntemler (detaylı açıklama)
- Algoritmalar ve tekniklerin çalışma prensibi
- Deneysel kurulum ve parametreler
- Veri setleri ve ön işleme adımları
- Matematiksel modeller (varsa, basitleştirerek)
- Basit bir örnekle adım adım açıklama

## 💡 Pratik Örnekler ve Senaryolar
- Konuyu günlük hayattan 2-3 detaylı örnekle açıkla
- Farklı kullanım senaryoları
- Somut uygulamalar
- Teknik olmayan kişilerin anlayabileceği benzetmeler

## 🏗️ Mimari ve Tasarım (Varsa)
- Sistem mimarisi
- Bileşenler ve aralarındaki ilişkiler
- Tasarım kararları ve gerekçeleri

## 📊 Deneysel Sonuçlar ve Bulgular
- Tüm deney sonuçları (detaylı)
- Performans metrikleri ve karşılaştırmalar
- Tablolar ve grafiklerdeki ana bulgular
- İstatistiksel anlamlılık
- Baseline metodlarla karşılaştırma
- Ablation study sonuçları (varsa)

## 🔍 Derinlemesine Analiz
- Sonuçların detaylı yorumu
- Neden bu sonuçlar elde edildi?
- Beklenmedik bulgular
- Edge case'ler ve özel durumlar

## 🔑 Anahtar Kavramlar ve Terimler
- Makalede geçen önemli terimler (12-15 madde)
- Her terim için detaylı açıklama
- İlgili kavramlar ve aralarındaki ilişkiler
- Örneklerle pekiştirme

## 💭 Kritik Değerlendirme
### Güçlü Yönler
- Metodolojik güçlü noktalar (5-7 madde)
- Özgün katkılar
- Güvenilirlik ve tekrarlanabilirlik

### Sınırlamalar ve Zayıf Yönlar
- Metodolojik sınırlamalar (5-7 madde)
- Veri seti kısıtlamaları
- Genelleme sorunları
- Potansiyel bias'lar

### Potansiyel Uygulamalar
- Endüstriyel uygulamalar (5-7 madde)
- Akademik kullanım alanları
- Gelecekte kullanılabileceği yerler

## 🌍 Gerçek Dünya Etkisi
- Bu çalışma nerelerde kullanılabilir?
- Kime fayda sağlar?
- Toplumsal etkileri
- Etik değerlendirmeler

## 📚 İlgili Çalışmalar ve Bağlam
- Önceki araştırmalarla ilişki
- Bu alandaki diğer önemli çalışmalar
- Literatürdeki konumu

## 🚀 Gelecek Araştırma Yönleri
- Yazarların önerdiği gelecek çalışmalar (detaylı)
- Çözülmemiş problemler
- Potansiyel iyileştirmeler
- Açık sorular

## 🎓 Öğrenilen Dersler
- Bu çalışmadan çıkarılabilecek ana dersler
- Diğer araştırmacılar için öneriler
- Pratik tavsiyeler

## 📖 Teknik Detaylar (İleri Seviye)
- Uygulama detayları
- Hyperparameter seçimleri
- Hesaplama karmaşıklığı
- Optimizasyon teknikleri

---

Makale Metni:

{text}

---

ÖNEMLİ NOTLAR:
1. Özeti olabildiğince DETAYLI ve KAPSAMLI yaz
2. Her bölümü eksiksiz doldur
3. Teknik terimleri hem açıkla hem de basit örnekler ver
4. Makale metnindekilerin hepsini kapsayacak şekilde detaylı yaz
5. Minimum 8000-10000 kelimelik detaylı özet oluştur
6. Tüm önemli noktalara değin, hiçbir detayı atlama
"""

        return prompt

    def save_summary(self, summary: str, output_path: Path):
        """
        Save summary to markdown file

        Args:
            summary: Summary text
            output_path: Path to save summary
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(summary)

            logger.info(f"Summary saved to: {output_path}")

        except Exception as e:
            logger.error(f"Error saving summary: {e}")

    def estimate_cost(self, text: str) -> dict:
        """
        Estimate API cost for summarization

        Args:
            text: Text to summarize

        Returns:
            Dictionary with cost estimation
        """
        # Rough estimation: 1 token ≈ 4 characters
        input_tokens = len(text) // 4
        output_tokens = self.max_tokens

        # GPT-4o-mini pricing (as of 2024)
        input_cost_per_1k = 0.00015  # $0.15 per 1M tokens
        output_cost_per_1k = 0.0006   # $0.60 per 1M tokens

        input_cost = (input_tokens / 1000) * input_cost_per_1k
        output_cost = (output_tokens / 1000) * output_cost_per_1k
        total_cost = input_cost + output_cost

        return {
            'input_tokens': input_tokens,
            'output_tokens': output_tokens,
            'estimated_cost_usd': round(total_cost, 6),
            'model': self.model
        }
