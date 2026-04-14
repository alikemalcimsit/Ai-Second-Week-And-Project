# 1. PROBLEM TANIMI (NEDEN AGENT VAR?)

> Kaynak kapsamı: Bu dokümandaki içerikler, Eden Marco'nun AI Agent kursunun 20-41. videoları arasındaki anlatımla hizalanmıştır.
> Görsel referanslar: ReAct Agent architecture, Chain vs Agent, Query-Thought-Action-Observation döngüsü, LangSmith hwchase17/react PromptTemplate, Layer 0-1-2 soyutlama şeması.

LLM (Büyük Dil Modelleri) 
LLM’ler devasa metin külliyatları üzerinde eğitilmiş istatistiksel modellerdir.
Bir soruyu yanıtlayabilir, metin üretebilir, özet çıkarabilir — ancak:

Güncel bilgiye erişemez (eğitim verisi kesintiye uğramıştır)

Dış dünya ile etkileşime geçemez (API çağrısı yapamaz, veritabanı sorgulayamaz)

Aksiyon alamaz (e-posta gönderemez, dosya yazamaz, buton tıklayamaz)

Sonucu doğrulayamaz (çıktısının gerçek dünyada başarılı olup olmadığını kontrol edemez)

🔍 LLM = bilgi üretir, ama iş yapamaz.

Kullanıcının doğal dilde ifade ettiği bir hedefi (goal) gerçek dünyada eyleme dönüştürmek.

Örnek:
Kullanıcı: “Hava durumu öğren”
LLM tek başına: “Bugün hava güneşli olabilir” (bilgisi yoksa uydurur veya bilemem der) → ❌ çözüm yok.

Çözüm:
Bir Agent:

Kullanıcı isteğini anlar.

Hangi araca (tool) ihtiyacı olduğuna karar verir (örnek: get_weather(city)).

Tool’u çağırır.

Gelen veriyi LLM ile doğal dile çevirir.

Kullanıcıya eylemin sonucunu bildirir.

✅ Agent = LLM + Araçlar + Karar mekanizması + Döngü kontrolü

Ana fikir:
LLM bir “beyin”dir. Agent ise o beynin elleri, gözleri ve dünyaya açılan kapısıdır.

LLM tek başına	LLM + Agent
Bilgi üretir	Bilgiye dayalı aksiyon alır
Statik çıktı	Dinamik iş akışı yürütür
Araçları kullanamaz	Araçları seçer ve kullanır
Hata düzeltmez	Hata alırsa alternatif yol dener
Gözlem yapamaz	Geri bildirimle kendini günceller


## 3. TOOL KAVRAMI (DÜNYAYA AÇILAN KAPI)
Tool nedir?
Tool (araç), bir Agent'ın LLM'in tek başına yapamayacağı dış dünya işlemlerini gerçekleştirmesini sağlayan fonksiyonel bir arayüzdür.

Tool'lar, Agent'a şu yetenekleri kazandırır:

🔍 Bilgi çekme (güncel, doğru, dış kaynaklı)

⚙️ İşlem yapma (hesaplama, dönüşüm, mantık)

💾 Veri yazma/okuma (dosya, veritabanı)

🌐 Harici sistemlere erişim (API'ler, servisler)

🚪 Tool = Agent'ın dünyaya açılan kapısı

Tool türleri ve örnekleri
Tür	Açıklama	Örnek
API Çağrıları	Harici servislerle iletişim	Weather API, Google Maps API, Slack API
Veritabanı	Yapılandırılmış veri sorgulama	SQL query, PostgreSQL, MongoDB
Arama	Bilgi keşfi ve indeksleme	Web search (Google/Bing), RAG, vector DB
Hesaplama	Kesin matematiksel işlemler	Calculator, unit converter, formül motoru
Dosya Sistemi	Yerel veya bulut depolama	Read/write file, CSV parser, PDF extractor
Kod Çalıştırma	Dinamik programlama	Python interpreter, bash shell, JS runtime


Kritik nokta:
Tool = Execution Layer (yürütme katmanı)

LLM:

Tool'un ne yaptığını bilir (açıklamasını okur)

Hangi tool'u ne zaman çağıracağına karar verir

Tool'dan dönen sonucu yorumlar

Ancak LLM:

❌ Tool'un kodunu çalıştıramaz

❌ API'ye ağ isteği gönderemez

❌ Veritabanına direkt bağlanamaz

Bu yüzden Agent, tool'ları bir yürütme ortamında (runtime) çağırır ve sonuçları LLM'e geri besler.

Tool çağırma akışı (basit)
```text
Kullanıcı: "İstanbul'da hava kaç derece?"
         ↓
    [Agent/LLM]
         ↓
    "get_weather tool'unu kullanmalıyım"
         ↓
    Tool çağrısı: get_weather(city="İstanbul")
         ↓
    [Execution Layer] → API → {"temp": 18}
         ↓
    LLM: "İstanbul'da şu an 18°C"
         ↓
```
Kullanıcıya yanıt
Özet tablosu
Özellik	LLM	Tool
İş mantığı	❌	✅
API çağrısı	❌	✅
Veri işleme	🟡 (sınırlı)	✅
Kesin hesaplama	❌ (halüsinasyon)	✅
Dış dünya erişimi	❌	✅


## 4. AGENT TANIMI (BURASI İLK "WOW" NOKTASI)

> 🖼️ **Görsel Açıklaması:** Bu görselde Agent'ın bir "Reasoning Engine" (Muhakeme Motoru) olarak nasıl konumlandığı ve dış araçları (Toolkit) nasıl kullandığı gösterilmektedir.

![Agent ve Toolkit Mimarisi](img/Ekran%20Resmi%202026-04-14%2012.23.44.png)

> 🖼️ **Görsel Açıklaması:** Geleneksel "Chain" (Zincir) yapısı geliştiricinin belirlediği sabit bir akışta ilerlerken, "Agent" yapısında kontrol akışını LLM'in kendisi belirler.

![Chain vs Agent Karşılaştırması](img/Ekran%20Resmi%202026-04-14%2012.23.56.png)

Agent nedir?
Agent = LLM + Tools + Decision Loop

> Kaynak (Video 20-41): Agent + Toolkit şeması ve Chain vs Agent kontrol akışı ekran görüntüleri.

```mermaid
flowchart LR
    subgraph Chain["Chain (Developer-defined control flow)"]
        C1[Step 1] --> C2[Step 2] --> C3[End]
    end
    subgraph Agent["Agent (LLM-defined control flow)"]
        A1[Step 1] --> A2{LLM}
        A2 --> A3[Step 2]
        A2 --> A1
        A3 --> A4[End]
    end
```

Bu formül, bir Agent'ın üç temel bileşenini özetler. Ancak bu bileşenlerin nasıl bir araya geldiği asıl sihirdir.

Agent'ın üç temel yeteneği
Her Agent, şu üç yeteneği ardışık ve döngüsel olarak kullanır:

```text
┌─────────────────────────────────────────┐
│                                         │
│   👁️ PERCEPTION  →  🧠 REASONING  →  🎯 ACTION   │
│      (algı)            (muhakeme)       (eylem)    │
│                                         │
│         ↑                               │
│         └─────────── DÖNGÜ ─────────────┘
│                                         │
└─────────────────────────────────────────┘
```
Yetenek	Ne işe yarar?	Agent ne yapar?
Perception (Algı)	Ortamı anlamak	Kullanıcı girdisini, tool sonuçlarını, hata mesajlarını okur
Reasoning (Muhakeme)	Ne yapacağına karar vermek	Hangi tool'u kullanacağını, hangi sırayla çağıracağını planlar
Action (Eylem)	Dış dünyayı değiştirmek	Tool'ları çalıştırır, API çağrısı yapar, veri yazar
İnsan benzetmesi
Agent'ı bir insan gibi düşünebiliriz:

İnsan	Agent
Gözleriyle görür → ortamı algılar	Perception → kullanıcı mesajını, tool dönüşlerini okur
Beyniyle düşünür → plan yapar, karar verir	Reasoning → LLM hangi tool'u çağıracağına, ne yapacağına karar verir
Elleriyle hareket eder → eylem gerçekleştirir	Action → tool'u çalıştırır, API'ye istek atar
💡 Agent = LLM'e bir beden ve irade vermek

Agent döngüsü adım adım
```text
1. 👁️ PERCEPTION
   "Kullanıcı ne dedi?"
   "Tool'dan ne geldi?"
   "Hata mı oluştu?"
              ↓
2. 🧠 REASONING  
   "Bu istek için hangi tool gerekli?"
   "Sıra hangi adımda?"
   "Önceki eylem başarılı mı?"
              ↓
3. 🎯 ACTION
   Tool'u çalıştır → sonuç al
              ↓
    (TEKRAR 1. adıma dön)
```
Basit örnek: "Hava durumu öğren"
Adım	İnsan	Agent
Perception	"Hava nasıl?" sorusunu duyar	Kullanıcı mesajını okur: "İstanbul'da hava kaç derece?"
Reasoning	"Hava durumuna bakmalıyım" diye düşünür	"get_weather tool'unu çağırmalıyım" kararını verir
Action	Telefonu açar, hava uygulamasını kontrol eder	get_weather(city="İstanbul") tool'unu çalıştırır
Perception	Ekranda 18°C yazdığını görür	Tool'dan {"temp": 18} sonucunu alır
Reasoning	"18 derece, cevap bu" diye düşünür	"Sonucu kullanıcıya yanıt olarak vermeliyim" kararı
Action	"Bugün 18 derece" der	Kullanıcıya "İstanbul'da 18°C" yanıtını üretir
"Wow" noktası nedir?
🚀 Agent, bir LLM'i pasif bir bilgi kaynağından aktif bir problem çözücüye dönüştürür.

Wow etkisi yaratan şey:

LLM sadece konuşmaz → düşünür, karar verir, harekete geçer

Hata yaparsa → yeniden düşünüp alternatif eylem dener

Birden fazla tool'u → planlayıp sırayla kullanabilir

Kullanıcıyla sadece sohbet etmez → onun adına iş yapar

Agent olmadan vs Agent ile
Durum	Sadece LLM	Agent (LLM + Tools + Loop)
"Hava durumu nedir?"	"Bilmiyorum, eğitim setim 2023'te bitti" veya uydurur	Algı → muhakeme → API çağır → yanıtla
"Dosyadaki sayıları topla"	"Dosyayı göremez, yapamam"	Algı → read_file tool → calculator tool → sonuç
"Google'da 'AI agent' ara"	Link uydurur (halüsinasyon)	Algı → search tool → gerçek linkleri getir
Özet
```text
┌─────────────────────────────────────────────────┐
│                                                 │
│          🤖 AGENT = LLM + TOOLS + LOOP          │
│                                                 │
│   👁️ Algı     →  🧠 Muhakeme  →  🎯 Eylem       │
│                                                 │
│   "Neler oluyor?"   "Ne yapmalı?"   "YAP!"      │
│                                                 │
└─────────────────────────────────────────────────┘
```
Agent = LLM'e gözler, beyin ve eller vermek
Pasif bilgi → Aktif aksiyon
Sohbet robotu → Otonom işçi

## 5. 3 KATMANLI MİMARİ
Mimarinin özü
Bir Agent sistemi, tıpkı bir insan vücudu gibi üç temel katmandan oluşur. Her katmanın net bir sorumluluğu vardır ve hepsi birlikte çalışarak "akıllı" davranışı oluşturur.

```text
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│                     🤖 AGENT SİSTEMİ                        │
│                                                             │
│   ┌─────────────────────────────────────────────────────┐   │
│   │                                                     │   │
│   │    1. LLM                    🧠 BEYİN               │   │
│   │         ↓                                           │   │
│   │    2. PROMPT                 ⚡ SİNİR SİSTEMİ       │   │
│   │         ↓                                           │   │
│   │    3. TOOLS                  ✋ ELLER               │   │
│   │                                                     │   │
│   └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```
Katman 1: LLM (🧠 BEYİN)
Ne işe yarar?
Düşünmek, anlamak, karar vermek, plan yapmak.

Neden beyin?

Bilgiyi işler

Mantık yürütür

Çıkarım yapar

Niyeti anlar

Strateji geliştirir

Tek başına yetersizdir çünkü:
Beyin vücutsuz düşünebilir ama hareket edemez.

```python
# Beyin ne yapar?
```
response = llm.generate(
    "Kullanıcı hava durumu sordu. Hangi tool'u kullanmalıyım?"
)
# Çıktı: "get_weather tool'unu kullan"
Katman 2: Tools (✋ ELLER)
Ne işe yarar?
Dış dünyaya müdahale etmek, iş yapmak, sonuç üretmek.

Neden eller?

API çağırır

Veritabanı sorgular

Hesaplama yapar

Dosya okur/yazar

Web'de arar

Tek başına yetersizdir çünkü:
Eller ne yapacaklarını bilmez, beyin olmadan rastgele hareket eder.

```python
# Eller ne yapar?
```
def get_weather(city):
    return api_call(f"weather/{city}")  # Gerçek API çağrısı
Katman 3: Prompt (⚡ SİNİR SİSTEMİ)
Ne işe yarar?
Beynin nasıl davranacağını, hangi kurallarla çalışacağını belirler.

Neden sinir sistemi?

Beyne talimatları iletir

Davranışın sınırlarını çizer

Hangi tool'ların kullanılabileceğini söyler

Hata durumunda ne yapılacağını tanımlar

🔑 KRİTİK: Prompt = Sistem davranışı

```python
# Sinir sistemi (system prompt)
```
SYSTEM_PROMPT = """
Sen bir asistansın. Şu tool'ları kullanabilirsin:
- get_weather(city): Hava durumu için
- calculate(expr): Matematik için

Kurallar:
1. Hava durumu sorulursa MUTLAKA get_weather kullan
2. Asla bilmediğin bir şeyi uydurma
3. Tool hata verirse kullanıcıya söyle
"""
Üç katman nasıl birlikte çalışır?
```text
Kullanıcı: "İstanbul'da hava kaç derece?"

                    ↓
    ┌───────────────────────────────────────┐
    │                                       │
    │  ⚡ SİNİR SİSTEMİ (PROMPT)            │
    │  "Hava durumu sorularında → weather   │
    │   tool'unu kullan"                    │
    │                                       │
    └───────────────────────────────────────┘
                    ↓
    ┌───────────────────────────────────────┐
    │                                       │
    │  🧠 BEYİN (LLM)                       │
    │  "Kullanıcı hava durumu sordu,        │
    │   prompt'ta weather tool dendi,       │
    │   o halde get_weather('İstanbul')     │
    │   çağırmalıyım"                       │
    │                                       │
    └───────────────────────────────────────┘
                    ↓
    ┌───────────────────────────────────────┐
    │                                       │
    │  ✋ ELLER (TOOLS)                     │
    │  get_weather('İstanbul')             │
    │  → API çağrısı                        │
    │  → {"temp": 18} döner                │
    │                                       │
    └───────────────────────────────────────┘
                    ↓
    Kullanıcı: "İstanbul'da 18 derece"
```
Katmanlar olmadan ne olur?
Eksik katman	Sonuç
Sadece LLM (beyin)	Düşünür ama harekete geçemez → felçli dahi
Sadece Tools (eller)	Hareket eder ama ne yapacağını bilmez → amaçsız robot
Sadece Prompt (sinir sistemi)	Talimatlar var ama uygulayacak beyin/eller yok → boş dosya
İnsan vücudu benzetmesi (tam versiyon)
İnsan	Agent	Görevi
🧠 Beyin	LLM	Düşünmek, karar vermek, planlamak
⚡ Sinir sistemi	Prompt	Beyne nasıl davranacağını öğretmek, kuralları koymak
✋ Eller	Tools	Dış dünyayla etkileşmek, iş yapmak
👁️ Gözler	Input/Context	Algılamak, veri toplamak
🦵 Bacaklar	Execution Loop	Hareketi sürdürmek, adım adım ilerlemek
En kritik cümle
Prompt olmadan LLM kaostur, tools olmadan LLM işe yaramaz, LLM olmadan hiçbir şey olmaz.

```text
🖥️ MİMARİ ÖZETİ:

┌─────────────┐
│   PROMPT    │ ← "Nasıl davranacağını söyler"
│ (sinir sistemi)│
└──────┬──────┘
       ↓
┌─────────────┐
│    LLM      │ ← "Ne yapacağına karar verir"
│   (beyin)   │
└──────┬──────┘
       ↓
┌─────────────┐
│   TOOLS     │ ← "Yapar, uygular, sonuç alır"
│   (eller)   │
└─────────────┘
💡 Bu üç katmanı doğru kur → Agent çalışır
```
Birini eksik veya hatalı kur → Agent çalışmaz

## 6. AGENT LOOP (ASIL KIRILMA NOKTASI)

> 🖼️ **Görsel Açıklaması:** Agent Loop'un temel kalbi: Soru (Query) gelir, LLM düşünür (Thought), eyleme karar verir (Action/Tool), aracı çalıştırıp sonucu gözlemler (Observation) ve yetecek veriyi toplayana kadar bu döngü (Loop) sürer.

![Agent Döngüsü (Reasoning Engine)](img/Ekran%20Resmi%202026-04-14%2012.24.55.png)


> Kaynak (özellikle Video 24, 20-41 aralığı): "Introduction to The Core Architecture of AI Agents: A Deep Dive" akış görselleri.

```mermaid
flowchart TD
    Q[Query] --> T{Thought}
    T -->|Action| Tool[Tool]
    Tool -->|Observation| T
    T -->|Finish| A[Answer]
```

Neden döngü? Asıl "kırılma" burada başlıyor
Çoğu insan Agent'ı şöyle sanır:

"Kullanıcı sorar → Agent tool çağırır → cevap verir. Bitti."

❌ Bu YANLIŞ.

Gerçek Agent asla tek seferde bitmez. Düşünür → Yapar → Görür → Tekrar düşünür → Belki farklı yapar.

🔥 KRİTİK CÜMLE:
Agent tek sefer değil, döngüsel sistemdir.

Agent Loop'un temel yapısı
Her Agent, şu 4 aşamayı defalarca tekrarlar:

```text
┌─────────────────────────────────────────────────────────┐
│                                                         │
│   👤 USER INPUT                                         │
│         ↓                                               │
│   ┌─────────────────────────────────────────────────┐   │
│   │                                                 │   │
│   │   💭 THOUGHT     ← "Ne yapmalıyım?"             │   │
│   │       ↓                                         │   │
│   │   ⚡ ACTION      ← Tool çağır, iş yap           │   │
│   │       ↓                                         │   │
│   │   👁️ OBSERVATION ← Tool'dan ne geldi?           │   │
│   │       ↓                                         │   │
│   │   🤔 DECISION    ← Yeterli mi? Tekrar etmeli mi?│   │
│   │                                                   │   │
│   └─────────────────────────────────────────────────┘   │
│         ↓ (eğer devam etmeli) veya ↑                    │
│         ↓ (eğer bitti)                                  │
│   ✅ FINAL ANSWER                                        │
│                                                         │
└─────────────────────────────────────────────────────────┘
```
Adım adım bir örnek: Hava durumu + Trafik
Kullanıcı: "İstanbul'da hava nasıl? Yağmur varsa trafik yoğun mu olur?"

Tur 1: Hava durumunu öğren
Aşama	Ne oluyor?
💭 Thought 1	"Önce hava durumunu öğrenmeliyim"
⚡ Action 1	get_weather("İstanbul")
👁️ Observation 1	{"condition": "rain", "temp": 14}
🤔 Decision 1	"Yağmur varmış. Şimdi trafik bilgisi gerekli"
Tur 2: Trafik bilgisini al
Aşama	Ne oluyor?
💭 Thought 2	"Yağmur var, trafik yoğunluğunu sorgulamalıyım"
⚡ Action 2	get_traffic("İstanbul")
👁️ Observation 2	{"congestion": "heavy", "delay": 25}
🤔 Decision 2	"Veriler tamam, şimdi kullanıcıya cevap verebilirim"
Tur 3: Son cevap
Aşama	Ne oluyor?
💭 Thought 3	"Hava yağmurlu (14°C), trafik yoğunluğu ağır (25dk gecikme)"
✅ Final Answer	"İstanbul'da hava yağmurlu ve 14°C. Yağmur nedeniyle trafik yoğunluğu ağır seviyede, yaklaşık 25 dakika gecikme bekleniyor."
Gördün mü? Ajan bir kerede bitmedi!
```text
Tur 1:  Thought → Action → Observation → Decision (devam)
```
Tur 2:  Thought → Action → Observation → Decision (devam)
Tur 3:  Thought → Final Answer (bitir)
Her turda karar değişebilir, yeni tool'lar çağrılabilir, hata olursa farklı yol denenebilir.

Gerçek bir Agent Loop örneği (hata yönetimi)
Kullanıcı: "Hesap bakiyemi göster"

Tur	Thought	Action	Observation	Decision
1	"Banka API'sini çağırmalıyım"	get_balance("12345")	❌ Error: Auth token expired	"Hata var, önce token yenilemeli"
2	"Token süresi dolmuş, yenile"	refresh_token()	✅ New token received	"Token hazır, tekrar dene"
3	"Şimdi bakiyeyi al"	get_balance("12345")	✅ Balance: 5.000 TL	"Veri geldi, cevap verebilirim"
4	-	Final Answer	"Bakiyeniz 5.000 TL"	-
🔥 Agent hata yedi → düşündü → alternatif aksiyon aldı → düzeldi → devam etti.

Sadece LLM olsaydı: "Üzgünüm, bir hata oluştu" derdi ve susardı.

Agent Loop'un gücü
Özellik	Açıklama
Planlama	Çok adımlı işleri sırayla yapabilir
Hata toleransı	Hata alınca alternatif yol dener
Ara bilgi kullanımı	Bir tool'dan çıktı, başka tool'a input olabilir
Karar değişimi	Gözlem sonucu strateji değiştirebilir
Doğrulama	Sonucu kontrol edip "yeterli mi?" diye sorabilir
Döngü ne zaman biter?
Agent Loop şu durumlardan birinde sonlanır:

✅ Final Answer → Kullanıcı sorusu tamamen cevaplandı

⛔ Max Iterations → Çok fazla tur atıldı (güvenlik)

🚨 Fatal Error → Kurtarılamayan hata

🙋 Need Human → Agent yetmiyor, insan yardımı gerek

Tek seferlik sistem vs Döngüsel sistem
Sadece LLM + tek tool	Agent Loop
1 adım → cevap	N adım → düşün → karar ver → uygula → gözlemle → tekrar
Hata olursa ölür	Hata olursa düzeltmeyi dener
Araç çağrısı sırası sabit	Sıra dinamik, gözleme göre değişir
"Ne yapacağını bilmez"	"Şu ana kadar ne yaptım, şimdi ne yapmalıyım?" diye bilgi tutar
Özet: Agent Loop'un ruhu
```text
Tek seferlik sorgu → ❌ Makine gibi
```
Döngü → ✅ Canlı gibi

Her turda:
  "Ne yaptım?"
  "Ne oldu?"
  "Şimdi ne yapmalıyım?"
🔁 Agent = Sürekli öğrenen, adapte olan, karar veren bir döngü.
LLM sadece bu döngünün içindeki "beyin"dir.

Görsel özet (akılda kalıcı)
```text
      ┌────────────────────────┐
      │                        │
      │    💭 THOUGHT          │
      │       ↓                │
      │    ⚡ ACTION           │
      │       ↓                │
      │    👁️ OBSERVATION      │
      │       ↓                │
      │    🤔 DECISION         │
      │       ↓                │
      └───────┼────────────────┘
              │ (tekrar veya bitir)
              ↓
         ✅ FINAL ANSWER
```


## 7. REACT FRAMEWORK (TEORİ TEMELİ)

> 🖼️ **Görsel Açıklaması:** hwchase17/react isimli meşhur prompt template. ReAct (Reason + Act) şemasının LLM'e sistem promptu olarak nasıl verildiğini (Thought, Action, Observation sıralaması) gösterir.

![ReAct Prompt Yapısı](img/Ekran%20Resmi%202026-04-14%2012.25.02.png)


> Kaynak (Video 20-41): ReAct Agent architecture görseli ve LangSmith üzerindeki hwchase17/react PromptTemplate ekranı.

Reason + Act = ReAct
ReAct = Reason + Act
Düşün ve harekete geç

ReAct, Agent'lara nasıl düşüneceklerini ve hareket edeceklerini öğreten ilk sistematik çerçevedir. 2022'de Yao ve arkadaşları tarafından ortaya atılmıştır.

🔑 ÖNEMLİ:
ReAct, LLM'e davranış öğreten ilk sistemdir.

ReAct öncesi vs sonrası
Dönem	Yaklaşım	Sorun
Öncesi	LLM'e sadece "tool kullan" denir	Ne zaman, neden, nasıl kullanacağını bilmez
ReAct ile	LLM'e adım adım düşünme ve aksiyon alma yapısı öğretilir	Agent mantıklı ve izlenebilir hale gelir
ReAct'in üç temel bileşeni
ReAct, her turda LLM'e şu üç şeyi üretmesini söyler:

```text
┌─────────────────────────────────────────────┐
│                                             │
│   💭 THOUGHT  →  "Ne yapmalıyım?"          │
│   ⚡ ACTION   →  Hangi tool, hangi input?   │
│   👁️ OBSERVATION → Tool'dan ne geldi?      │
│                                             │
│   (ve bu döngü tekrar eder)                │
│                                             │
└─────────────────────────────────────────────┘
```
Bileşen	Anlamı	Örnek
Thought (Düşünce)	Şu an ne yapmam gerektiğine dair muhakeme	"Kullanıcı hava durumu sordu, o yüzden weather API'yi çağırmalıyım"
Action (Eylem)	Hangi tool'u hangi parametreyle çalıştıracağım	get_weather(city="İstanbul")
Observation (Gözlem)	Tool'dan dönen sonuç (ham veri)	{"temp": 18, "condition": "rain"}
ReAct formatı (nasıl görünür?)
Bir Agent'ın iç düşünce akışı şöyle görünür:

```text
Thought: Kullanıcı İstanbul'da hava durumunu sordu. Hava durumu bilgisi için weather tool'unu kullanmalıyım.
```
Action: get_weather(city="İstanbul")
Observation: {"temp": 18, "condition": "rain", "humidity": 85}

Thought: Yağmur varmış. Kullanıcıya hem sıcaklığı hem de yağmur durumunu söylemeliyim.
Action: Final Answer
Observation: İstanbul'da şu an 18°C ve yağmurlu.
Dikkat:
Thought = LLM'in iç konuşması (kullanıcıya gitmez)
Action = Tool çağrısı (sistem çalıştırır)
Observation = Tool sonucu (LLM'e geri beslenir)
Final Answer = Kullanıcıya giden yanıt

ReAct neden devrim niteliğinde?
Öncesi (sadece Chain-of-Thought):

LLM düşünür → cevap verir

Ama dış dünyaya müdahale edemez

ReAct ile:

LLM düşünür → eylem alır → sonucu gözlemler → tekrar düşünür

Düşünce ve eylem iç içedir

```text
Chain-of-Thought:      Thought → Thought → Thought → Answer

```
ReAct:                 Thought → Action → Observation → Thought → Action → ... → Answer
Gerçek örnek: "Ali'nin yaşı kaç?"
Agent'ın elinde şu tool'lar var:

search(query): Web'de ara

calculate(expr): Matematik yap

ReAct döngüsü:

```text
Thought: Ali'nin yaşını bilmiyorum. Önce web'de aramalıyım.
```
Action: search("Ali'nin yaşı")
Observation: "Ali 1995 yılında doğdu"

Thought: Doğum yılı 1995. Şimdi kaç yaşında olduğunu hesaplamalıyım.
Action: calculate("2025 - 1995")
Observation: "30"

Thought: Ali'nin yaşı 30 olarak hesaplandı. Artık cevap verebilirim.
Action: Final Answer
Observation: Ali 30 yaşındadır.
ReAct'in kazandırdığı yetenekler
Yetenek	Açıklama
İzlenebilirlik	Agent'ın neden bir tool'u çağırdığını anlayabiliriz
Planlama	Birden fazla adımı sırayla düşünüp uygulayabilir
Hata yönetimi	Observation hata içeriyorsa, Thought bu hatayı fark edip yeni aksiyon alabilir
Dinamik karar	Gözleme göre bir sonraki aksiyonu değiştirebilir
ReAct olmadan ne olur?
Durum	ReAct yok	ReAct var
Karmaşık soru	LLM tek seferde cevap üretmeye çalışır → genelde başarısız	Agent adım adım düşünür → başarı oranı yüksek
Tool hata verdi	"Bir hata oluştu" der ve durur	Observation hatayı görür, Thought "token yenilemem gerek" diyerek düzelir
Çok adımlı iş	Sırayı şaşırır	Her Thought bir önceki Observation'a dayanır
ReAct'in özeti
```text
┌────────────────────────────────────────────────────────┐
│                                                        │
│   REACT = REASON + ACT                                │
│                                                        │
│   "Düşün, yap, gör, tekrar düşün, tekrar yap"        │
│                                                        │
│   ┌──────────────────────────────────────────────┐    │
│   │                                              │    │
│   │   Thought  "Şimdi ne yapmalı?"              │    │
│   │      ↓                                      │    │
│   │   Action   Tool'u çalıştır                  │    │
│   │      ↓                                      │    │
│   │   Observation Sonucu gör                     │    │
│   │      ↓                                      │    │
│   │   (Tekrar Thought'e dön)                    │    │
│   │                                              │    │
│   └──────────────────────────────────────────────┘    │
│                                                        │
│   🔑 LLM'e davranış öğreten ilk sistem                │
│   🔑 Agent'ların standardı haline geldi               │
│                                                        │
└────────────────────────────────────────────────────────┘
```
Neden ReAct önemli?
Teorik temel: Agent davranışını formel bir çerçeveye oturttu

Pratik çalışıyor: Başarı oranını dramatik artırdı

Herkes kullanıyor: LangChain, AutoGPT, babyAGI hepsi ReAct tabanlı

İnsan gibi düşünüyor: İnsanlar da "düşün → yap → gör → düşün" yapar

🔥 ReAct olmadan Agent olmaz.
Her Agent arkasında bir ReAct döngüsü taşır.

## 8. TOOL CALLING vs FUNCTION CALLING (MODERN DÜNYA)

> 🖼️ **Görsel Açıklaması:** Tool Calling sürecinde, modelin ürettiği düz metin (format string) bir parser yardımıyla parse edilirken standartlaşmanın (JSON vb.) ve function calling'in hayatı nasıl kolaylaştırdığı gösteriliyor.

![Tool Format Parsing](img/Ekran%20Resmi%202026-04-14%2012.27.31.png)

İkisi aynı şey değil
Çoğu insan "tool calling" ve "function calling"i karıştırır. Aynı değiller.

🔥 KRİTİK CÜMLE:
Function calling = tool calling'in production versiyonu

Temel fark (bir cümlede)
Kavram	Özet
Tool Calling	Genel konsept, LLM'in "bir araç çağırmasıı gerektiğini" söylemesi
Function Calling	Belirli bir JSON şeması ile yapılan, production-ready implementasyon
Tool Calling (genel kavram)
Tool calling, bir LLM'in herhangi bir dış aracı kullanması gerektiğini belirttiği genel paradigmadır.

Nasıl çalışır (basit hali):

```text
LLM çıktısı:
"ACTION: get_weather(city='İstanbul')"

```
Sistem bunu parser ile okur
→ Tool'u bul
→ Parametreyi ayıkla
→ Çalıştır
Sorunları:

❌ Serbest metin → parser hatalarına açık

❌ Parametre tipleri belli değil (string mi int mi?)

❌ Hata yönetimi zayıf

❌ Büyük sistemlerde kırılgan

```python
# Tool calling (serbest format)
```
llm_output = "ACTION: calculate(5 + 3)"  # string içinde, kolayca bozulabilir
Function Calling (production versiyonu)
Function calling, LLM'in doğrudan JSON formatında yapılandırılmış çıktı ürettiği modern yöntemdir.

Nasıl çalışır:

```json
// LLM'in ürettiği çıktı (JSON)
{
  "name": "get_weather",
  "arguments": {
    "city": "İstanbul",
    "unit": "celsius"
  }
}
```
Özellikleri:

✅ JSON şeması zorunlu

✅ Tip güvenli (string, int, boolean, vs.)

✅ Zorunlu/opsiyonel parametreler

✅ Validation yapılabilir

✅ Production'da güvenilir

Karşılaştırma tablosu
Özellik	Tool Calling	Function Calling
Format	Serbest metin / herhangi bir format	JSON (standart)
Parser gereksinimi	Evet (kırılgan)	Hayır (native JSON)
Tip güvenliği	Yok	Var (schema ile)
Zorunlu parametre	Belirtilmez	Şemada tanımlı
Hata yönetimi	Zayıf	Güçlü (validation)
Production ready	❌ Hayır	✅ Evet
Örnek	"ACTION: get_weather Istanbul"	{"name":"get_weather","args":{"city":"Istanbul"}}
Örnek: Aynı iş, iki farklı yaklaşım
Tool Calling (eski/yamuk)
```text
LLM çıktısı:
```
Thought: Hava durumunu öğrenmeliyim
Action: get_weather Istanbul
Observation: ??? 

Sistem yapması gereken:
1. "Action:" satırını bul (regex)
2. Tool ismini ayıkla ("get_weather")
3. Parametreyi ayıkla ("Istanbul")
4. Çalıştır
5. Hata? Çökmüş olabilir
Function Calling (modern/sağlam)
```python
# Önce sisteme tool'ları TANITIYORSUN
```
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Şehir için hava durumunu getirir",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Şehir adı"
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "Sıcaklık birimi"
                    }
                },
                "required": ["city"]
            }
        }
    }
]

# LLM çağrısı (tool_choice ile)
response = llm.chat(
    messages=[...],
    tools=tools,
    tool_choice="auto"  # LLM karar versin
)

# LLM'in döndüğü şey (garantili JSON)
tool_call = response.tool_calls[0]
# tool_call.name = "get_weather"
# tool_call.arguments = {"city": "İstanbul", "unit": "celsius"}
Neden function calling "production versiyonu"?
Production gereksinimi	Tool Calling	Function Calling
Deterministik çıktı	❌ (LLM farklı format üretebilir)	✅ (JSON şeması zorunlu)
Validation	❌ (manuel regex ile kısmen)	✅ (JSON schema validation)
Hata mesajları	❌ ("parse hatası"ndan öteye gitmez)	✅ (hangi parametre eksik, hangi tip yanlış)
Monitoring	❌ (string log'ları)	✅ (yapılandırılmış log)
Test edilebilirlik	❌ (rastgele format)	✅ (mock JSON)
Hangi model neyi destekliyor?
Model	Function Calling desteği
OpenAI (GPT-4, GPT-3.5)	✅ Evet (öncü)
Anthropic Claude	✅ Evet (tool_use)
Google Gemini	✅ Evet (function calling)
Mistral / Llama 3	🟡 Kısmen / 3rd party
Açık kaynak modeller	🟡 Tool calling var, function calling zayıf
OpenAI function calling'i popülerleştirdi, sonra herkes takip etti.

Pratikte ne kullanmalısın?
```text
Eğer production sistemi yazıyorsan:
→ FUNCTION CALLING kullan
→ JSON schema, tip güvenliği, validation

```
Eğer prototip / hackathon / kişisel proje:
→ TOOL CALLING yeterli olabilir
→ Ama production'a taşıyacaksan mutlaka function calling'e geç
Özet (akılda kalıcı)
```text
┌─────────────────────────────────────────────────────┐
│                                                     │
│   TOOL CALLING        vs        FUNCTION CALLING   │
│   (genel konsept)                (OpenAI vb.)       │
│                                                     │
│   "ACTION: tool(param)"      {"name":"tool",        │
│                                "args":{"param":x}}   │
│                                                     │
│   ↓                              ↓                  │
│   Serbest metin                JSON schema         │
│   Parser gerekli               Native parse        │
│   Kırılgan                     Sağlam              │
│   Prototip için               PRODUCTION İÇİN      │
│                                                     │
└─────────────────────────────────────────────────────┘
🔥 Function calling = tool calling'in production versiyonu
```
Birini seçmek zorundaysan → function calling

Son cümle
Tool calling fikirdir, function calling gerçektir.
Teori ile pratik arasındaki fark budur.



## 9. OBSERVATION (SENIOR NOKTA)
Observation nedir?
Observation = Feedback

Çoğu kişi observation'ı sadece "tool'dan dönen veri" olarak görür.
❌ Bu JUNIOR bakışıdır.

🔥 SENIOR bakışı:
Observation = Bir sonraki aksiyonu belirleyen karar girdisidir.

Observation sadece ne olduğunu söylemez.
"Şimdi ne yapacağımı" da belirler.

Observation üç şeydir
```text
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   OBSERVATION =                                             │
│                                                             │
│   1. 📊 DATA     → Tool'dan dönen ham sonuç                │
│   2. 🔍 CONTEXT  → Bu sonuç ne anlama geliyor?             │
│   3. ⚡ TRIGGER  → Bir sonraki aksiyonun ne olacağı        │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```
Seviye	Observation'ı görme şekli	Sonuç
Junior	"Tool'dan gelen veri"	Pasif, sadece okur
Mid	"LLM'e geri beslenen bilgi"	Arada karar değiştirebilir
Senior	"Bir sonraki aksiyonun belirleyicisi"	Dinamik, plan kırabilir
Örnek: "Yağmur var" → plan değişir
Kullanıcı: "İstanbul'da ne yapmalıyım?"

Agent'ın ilk planı:

```text
1. Hava durumunu öğren
2. Mekan öner (hava güzelse açık hava, yağmurluysa kapalı)
```
Tur 1:

```text
Thought: Önce hava durumunu öğrenmeliyim
```
Action: get_weather("İstanbul")
Observation: {"condition": "rain", "temp": 14}
Bu observation ne söylüyor?

Sadece "yağmur var" değil

"Açık hava mekanları önerme, kapalı mekanlara yönel"

Tur 2:

```text
Thought: Yağmur yağıyor. O zaman kapalı mekan önermeliyim.
```
Action: suggest_indoor_places("İstanbul")
Observation: ["Sinema", "AVM", "Müze", "Kafe"]

Thought: Artık cevap verebilirim
Final Answer: İstanbul'da yağmur var (14°C). Kapalı mekanlar öneririm: Sinema, AVM, Müze, Kafe
🔥 Observation olmasaydı: Aynı plana devam eder, "hava güzel, açık havada yürüyüş yap" derdi.

Observation'ı anlamlı kılan nedir?
Observation tek başına bir JSON objesidir.
Ama doğru bağlamla beslendiğinde karar mekanizmasının kalbi olur.

İşte bu noktada SCRATCHPAD devreye girer.

📝 SCRATCHPAD (Düşünce Defteri)
Scratchpad nedir?
Scratchpad, Agent'ın şu ana kadar ne düşündüğünü, ne yaptığını, ne gözlemlediğini tuttuğu geçici bellektir.

Scratchpad = Agent'ın kısa süreli hafızası + çalışma alanı

Her turda scratchpad'e yeni Thought, Action, Observation eklenir.
LLM her yeni turda tüm scratchpad'i görür.

Scratchpad içinde ne var?
```text
┌─────────────────────────────────────────────────────────────┐
│                    SCRATCHPAD                               │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  📋 SYSTEM PROMPT (değişmez)                               │
│     • Rol: "Sen bir asistansın"                            │
│     • Kurallar: "Asla uydurma, tool kullan"                │
│     • Format: "Thought/Action/Observation şeklinde yaz"    │
│                                                             │
│  🛠️ TOOL AÇIKLAMALARI (değişmez)                           │
│     • get_weather(city): Hava durumu                       │
│     • search(query): Web'de ara                            │
│     • calculate(expr): Matematik                           │
│                                                             │
│  📜 GEÇMİŞ ADIMLAR (her tur eklenir)                       │
│     • Tur 1: Thought: Hava durumunu öğren                  │
│     • Tur 1: Action: get_weather("İstanbul")               │
│     • Tur 1: Observation: {"condition": "rain"}            │
│     • Tur 2: Thought: Yağmur var, kapalı mekan önermeli    │
│     • Tur 2: Action: suggest_indoor("İstanbul")            │
│     • Tur 2: Observation: ["Sinema", "Müze"]               │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```
Scratchpad neden kritik?
Scratchpad olmadan:

LLM her turda sıfırdan başlar

Daha önce ne yaptığını unutur

Aynı tool'u tekrar tekrar çağırabilir

Plan yapamaz

Scratchpad ile:

LLM bağlamı korur

"Daha önce denedim, işe yaramadı" diyebilir

Adım adım plan yürütebilir

Observation'lar birikir ve karar kalitesi artar

Sistemin tamamı: Prompt + Tool Descriptions + Scratchpad
Bir Agent'ın her turda LLM'e gönderdiği şey aslında şudur:

```text
┌─────────────────────────────────────────────────────────────┐
│                    SYSTEM PROMPT                            │
│  (sabit - her turda gider)                                 │
│                                                             │
│  "Sen bir asistansın. Şu kurallara uy: ..."               │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│                    TOOL DESCRIPTIONS                        │
│  (sabit - her turda gider)                                 │
│                                                             │
│  "Kullanabileceğin tool'lar:                               │
│   - get_weather(city): string → json                       │
│   - search(query): string → list                           │
│   ..."                                                      │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│                    SCRATCHPAD                               │
│  (dinamik - her tur büyür)                                 │
│                                                             │
│  [Tur 1]                                                    │
│  Thought: Kullanıcı hava durumu sordu...                   │
│  Action: get_weather("İstanbul")                           │
│  Observation: {"temp": 18, "condition": "rain"}            │
│                                                             │
│  [Tur 2]                                                    │
│  Thought: Yağmur var, plan değişmeli...                    │
│  Action: suggest_indoor("İstanbul")                        │
│  Observation: ["Sinema", "Müze"]                           │
│                                                             │
│  [Tur 3] (şimdiki)                                         │
│  Thought: Artık cevap verebilirim...                       │
└─────────────────────────────────────────────────────────────┘
```
Observation'ın scratchpad içindeki rolü
Her Observation, scratchpad'e yeni bir satır olarak eklenir.
Bu satır, sonraki Thought'ları doğrudan etkiler.

```python
# Scratchpad içindeki observation örnekleri ve tetikledikleri

```
Observation: {"error": "API key expired"}
→ Sonraki Thought: "Token süresi dolmuş, önce refresh_token çağırmalıyım"

Observation: {"temp": 18, "condition": "rain"}  
→ Sonraki Thought: "Yağmur var, kapalı mekan önermeliyim"

Observation: []  # search sonucu boş
→ Sonraki Thought: "Hiç sonuç bulamadım, farklı anahtar kelime denemeliyim"

Observation: {"balance": 5000}
→ Sonraki Thought: "Bakiye yeterli, işleme devam edebilirim"
Senior seviyesinde observation yönetimi
Senior yetkinliği	Açıklama
Hata observation'larını tanımak	"Error", "timeout", "null" gibi değerleri görünce ne yapılacağını bilmek
Boş observation'ları yorumlamak	[] veya null gelince "veri yok" değil, "alternatif aksiyon al" demek
Kısmi observation'larla çalışmak	Eksik veri geldiğinde bile bir sonraki aksiyonu belirleyebilmek
Observation zinciri kurmak	Observation A → Action B → Observation C → Action D planını kurabilmek
Scratchpad temizliği	Gereksiz observation'ları context'ten atmak (token limiti için)
Gerçek örnek: Hata observation'ı
```text
Scratchpad:

```
Thought: Kullanıcının bakiyesini sorgulamalıyım
Action: get_balance("12345")
Observation: {"error": "authentication_failed", "message": "Token expired"}

Thought: (SENIOR) Authentication hatası aldım. Token süresi dolmuş.
Action: refresh_auth_token()
Observation: {"success": true, "new_token": "eyJ..."}

Thought: Token yenilendi, şimdi bakiyeyi tekrar sorgulayabilirim
Action: get_balance("12345", token="eyJ...")
Observation: {"balance": 5000}

Thought: Bakiye alındı, cevap verebilirim
Final Answer: Bakiyeniz 5.000 TL
🔥 Junior olsaydı: "Hata oluştu" deyip dururdu.
Senior Agent: Hata observation'ını tanır, düzeltici aksiyon alır, devam eder.

Özet: Observation'ın gücü
```text
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   OBSERVATION = FEEDBACK                                    │
│                                                             │
│   "Sadece ne olduğunu değil,                              │
│    bir sonraki ne yapılacağını da söyler."                 │
│                                                             │
│   ┌─────────────────────────────────────────────────────┐   │
│   │                                                     │   │
│   │   VERİ       →   "Yağmur yağıyor"                  │   │
│   │   KARAR      →   "Kapalı mekan öner"               │   │
│   │   AKSİYON    →   suggest_indoor()                  │   │
│   │                                                     │   │
│   └─────────────────────────────────────────────────────┘   │
│                                                             │
│   SCRATCHPAD = Observation'ların biriktiği yer             │
│   Prompt + Tool Descriptions + Scratchpad = Agent'in beyni │
│                                                             │
└─────────────────────────────────────────────────────────────┘
🔥 Senior bilir: Observation sadece veri değildir.
```
Bir sonraki aksiyonun belirleyicisidir.
Ve scratchpad olmadan observation anlamsızdır.

## 10. LANGCHAIN NE YAPAR?

> 🖼️ **Görsel Açıklaması:** LangChain'in sağladığı soyutlama katmanları (Layer 0, Layer 1, Layer 2). En temelde "create_agent" gibi en üst seviye fonksiyonlardan, en alt seviyedeki raw ReAct prompt string'ine kadar inen hiyerarşiyi gösterir.

![LangChain Soyutlama Katmanları](img/Ekran%20Resmi%202026-04-14%2013.22.00.png)

![LangChain Katman Detayları](img/Ekran%20Resmi%202026-04-14%2013.22.03.png)


> Kaynak (Video 20-41): Layer 0 -> Layer 1 -> Layer 2 soyutlama şeması.
> Layer 0: create_agent soyutlaması
> Layer 1: LangChain function calling veya raw JSON schema
> Layer 2: Raw ReAct prompt (regex + scratchpad)

LangChain nedir? (Tek cümle)
🔥 LangChain = Agent Runtime Engine

LangChain, Agent sistemlerini sıfırdan yazmana gerek kalmadan çalıştırmanı sağlayan bir orchestration katmanıdır.

Ne yapar? (Üç temel iş)
```text
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│                    LANGCHAIN                                │
│                                                             │
│   ┌─────────────────────────────────────────────────────┐   │
│   │                                                     │   │
│   │   1. 🔁 LOOP'U SENİN YERİNE KURAR                   │   │
│   │      (Agent döngüsünü yönetir)                      │   │
│   │                                                     │   │
│   │   2. 📝 PROMPT ORCHESTRATION                        │   │
│   │      (Prompt'ları yönetir, scratchpad tutar)        │   │
│   │                                                     │   │
│   │   3. 🧭 TOOL ROUTING                                │   │
│   │      (Hangi tool'un çağrılacağını yönlendirir)      │   │
│   │                                                     │   │
│   └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
1. 🔁 Loop'u senin yerine kurar
```
Sen olmadan LangChain:

```python
# Bunları KENDİN yazmak zorundasın
```
scratchpad = []
max_iterations = 10

while len(scratchpad) < max_iterations:
    # LLM çağrısı
    response = llm.generate(prompt + scratchpad)
    
    # Parse et (Action: ... satırını bul)
    if "Action:" in response:
        tool_name = parse_tool(response)
        tool_input = parse_input(response)
        
        # Tool'u bul ve çalıştır
        tool = find_tool(tool_name)
        observation = tool.run(tool_input)
        
        # Scratchpad'e ekle
        scratchpad.append(f"Action: {tool_name}")
        scratchpad.append(f"Observation: {observation}")
    else:
        break

# Final answer'ı parse et
final = parse_final(scratchpad)
LangChain ile:

```python
from langchain.agents import create_react_agent, AgentExecutor

```
# Agent'ı kur (loop, parsing, routing HAZIR)
agent = create_react_agent(llm, tools, prompt)

# Executor döngüyü çalıştırır
executor = AgentExecutor(agent=agent, tools=tools, max_iterations=10)

# Tek satırda çalışır
result = executor.invoke({"input": "İstanbul'da hava nasıl?"})
LangChain olmadan: Loop'u, parse'ı, state yönetimini SEN yazarsın.
LangChain ile: Hepsi hazır.

2. 📝 Prompt Orchestration
LangChain, prompt'ları yönetir ve scratchpad'i otomatik tutar.

Yaptığı iş	Detay
System prompt ekleme	Agent'ın rolünü, kurallarını otomatik ekler
Tool açıklamalarını formatlama	Tool listesini prompt'a doğru formatta koyar
Scratchpad yönetimi	Her turda geçmiş adımları prompt'a ekler
Output parsing	LLM'den gelen çıktıyı Thought/Action/Observation diye ayırır
Senin yazmandan kurtardığı şey:

```python
# LangChain olmadan (elle yapman gereken)
```
prompt = f"""
System: Sen bir asistansın. Şu tool'ları kullan: {tool_descriptions}

Kullanıcı: {user_input}

Geçmiş adımlar:
{chr(10).join(scratchpad)}

Şimdi şu formatta devam et:
Thought: ...
Action: ...
"""

# LangChain ile
# Sadece template'i tanımlarsın, gerisini o halleder
3. 🧭 Tool Routing
LangChain, LLM'in çağırmak istediği tool'u bulur ve çalıştırır.

Routing süreci:

```text
LLM çıktısı: "Action: get_weather('İstanbul')"
                    ↓
           LangChain Parser
                    ↓
    tool_name = "get_weather"
    tool_input = "İstanbul"
                    ↓
        Tool Registry'de ara
                    ↓
    get_weather fonksiyonunu bul
                    ↓
        tool.run("İstanbul") çalıştır
                    ↓
    Observation = {"temp": 18}
                    ↓
         Scratchpad'e ekle
```
Senin yazmandan kurtardığı şey:

```python
# LangChain olmadan (elle yapman gereken)
```
TOOL_REGISTRY = {
    "get_weather": get_weather_function,
    "search": search_function,
    "calculate": calculate_function
}

def route_tool(tool_name, tool_input):
    if tool_name not in TOOL_REGISTRY:
        raise Exception(f"Tool {tool_name} bulunamadı")
    
    tool_func = TOOL_REGISTRY[tool_name]
    return tool_func(tool_input)

# LangChain ile
# Sadece tools listesini ver, routing otomatik
LangChain mimarisi (basit)
```text
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   KULLANICI                                                 │
│      ↓                                                      │
│   ┌─────────────────────────────────────────────────────┐   │
│   │              AGENT EXECUTOR                          │   │
│   │  (loop'u yönetir, max_iterasyon kontrolü)          │   │
│   └─────────────────────────────────────────────────────┘   │
│      ↓                                                      │
│   ┌─────────────────────────────────────────────────────┐   │
│   │              PROMPT TEMPLATE                         │   │
│   │  (system + tools + scratchpad + user input)         │   │
│   └─────────────────────────────────────────────────────┘   │
│      ↓                                                      │
│   ┌─────────────────────────────────────────────────────┐   │
│   │                    LLM                               │   │
│   │  (OpenAI, Anthropic, local, etc.)                   │   │
│   └─────────────────────────────────────────────────────┘   │
│      ↓                                                      │
│   ┌─────────────────────────────────────────────────────┐   │
│   │              OUTPUT PARSER                           │   │
│   │  (Thought/Action/Observation diye ayır)             │   │
│   └─────────────────────────────────────────────────────┘   │
│      ↓                                                      │
│   ┌─────────────────────────────────────────────────────┐   │
│   │               TOOL ROUTER                            │   │
│   │  (tool'u bul, çalıştır, observation al)             │   │
│   └─────────────────────────────────────────────────────┘   │
│      ↓                                                      │
│   (tekrar PROMPT TEMPLATE'e - scratchpad güncellendi)      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```
LangChain olmadan vs LangChain ile
İhtiyacın olan şey	LangChain olmadan	LangChain ile
Agent loop	Kendin while döngüsü yazarsın	AgentExecutor hazır
Prompt yönetimi	Kendin formatlarsın	PromptTemplate hazır
Scratchpad	Kendin liste tutarsın	Otomatik eklenir
Output parsing	Kendin regex yazarsın	OutputParser hazır
Tool routing	Kendin if/else yazarsın	Tool registry hazır
Hata yönetimi	Kendin try/except yazarsın	Built-in retry/fallback
Token sayma	Kendin hesaplarsın	Callback handler var
Loglama	Kendin print eklersin	Built-in tracing
Kritik anlaşılması gereken
LangChain, Agent'ı SİHİRLİ yapmaz.

LangChain sadece altyapıyı kurar.
Agent'ın akıllı olması, hala LLM'e ve prompt'un kalitesine bağlıdır.

```text
LangChain = Araba şasisi + direksiyon + pedal
```
LLM + Prompt = Motor

İyi şasi + kötü motor = yavaş araba
Kötü şasi + iyi motor = çalışmaz
İyi şasi + iyi motor = hızlı araba
Ne zaman LangChain kullanmalısın?
Durum	Karar
Prototip / MVP	✅ KESİNLİKLE KULLAN (hızlı çıkar)
Production basit Agent	✅ KULLAN (test edilmiş loop)
Production karmaşık Agent	🟡 DÜŞÜN (LangChain overhead ekler, bazen kendi yazman daha iyi)
Sadece function calling lazım	❌ GEREK YOK (direkt OpenAI API yeter)
Öğrenmek / eğitim	✅ KULLAN (konseptleri gösterir)
Özet (akılda kalıcı)
```text
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   LANGCHAIN = AGENT RUNTIME ENGINE                         │
│                                                             │
│   Sen sadece:                                              │
│   • LLM'yi seçersin                                        │
│   • Tool'ları yazarsın                                     │
│   • Prompt'u hazırlarsın                                   │
│                                                             │
│   LangChain yapar:                                         │
│   • 🔁 Loop'u kurar                                        │
│   • 📝 Prompt'u orchestrate eder                          │
│   • 🧭 Tool routing yapar                                  │
│   • 📜 Scratchpad tutar                                    │
│   • ⚠️ Hata yönetir                                        │
│   • 📊 Log tutar                                           │
│                                                             │
│   Sonuç: Sen Agent yazmazsın, Agent KULLANIRSIN.           │
│                                                             │
└─────────────────────────────────────────────────────────────┘
🔥 LangChain = Agent'ların işletim sistemi
```
Sıfırdan yazmak yerine, hazır motoru kullanırsın.

## 📚 Görsel Kaynak Haritası (Eden Marco, Video 20-41)

- Agent tanımı: Agent + Toolkit şeması
- Kontrol akışı farkı: Chain vs Agent diyagramı
- Agent loop: Query -> Thought -> Action -> Observation -> Answer akışı
- ReAct prompt kurgusu: LangSmith hwchase17/react PromptTemplate
- Soyutlama katmanları: Layer 0-1-2 (LangChain -> raw function calling -> raw ReAct)

## 🧪 Learning Journey / Interview Practice (Real Questions I Asked)

Bu bölüm, AI Agent sistemlerini öğrenirken yaptığım gerçek sorular ve bu sorular üzerinden gelişimimi gösterir.

Amaç:
> Sadece teoriyi değil, düşünme sürecini ve eksik noktaları da anlamak.

---

## ❓ 1. “Function Calling ve Tool Calling farkı nedir?”

### 💬 Soru:
Function calling ile tool calling arasındaki fark nedir?

### 🧠 Öğrenilen:
- Tool Calling = genel kavramdır (API, DB, search gibi tüm dış aksiyonlar)
- Function Calling = tool calling’in structured (JSON schema) versiyonudur

### 🔥 Kritik anlayış:
Function calling, LLM output’unu kontrol edilebilir hale getirir.

### 💡 Gerçek dünya örneği:
- Tool calling → LLM “weather API kullan” der (serbest format)
- Function calling → LLM JSON üretir ve backend direkt execute eder

---

## ❓ 2. “LLM bir fonksiyonun ne iş yaptığını nasıl anlar?”

### 💬 Soru:
LLM bir tool’un hangi durumda kullanılacağını nasıl seçiyor?

### 🧠 Öğrenilen:
- LLM “anlamaz”, pattern match yapar
- Tool description + prompt + örnekler üzerinden karar verir

### 🔥 Kritik anlayış:
LLM karar vermez, olasılık hesaplar.

### 💡 Gerçek dünya örneği:
“hava durumu” kelimesi → weather tool ile eşleşir

---

## ❓ 3. “Agent nedir?”

### 💬 Soru:
Agent nedir ve LangChain ReAct agent nasıl çalışır?

### 🧠 Öğrenilen:
Agent:
- LLM + Tools + Loop sistemidir

### 🔁 Çalışma döngüsü:
Thought → Action → Observation → Thought

### 🔥 Kritik anlayış:
Agent = tek seferlik cevap değil, döngüsel karar sistemi

---

## ❓ 4. “LangChain agent’in core component’leri nelerdir?”

### 💬 Soru:
LLM, tools ve prompt structure nasıl birlikte çalışır?

### 🧠 Öğrenilen:

- LLM → reasoning engine
- Tools → execution layer
- Prompt → kontrol ve davranış sistemi

### 🔥 Kritik anlayış:
Prompt, LLM’in nasıl davranacağını belirleyen işletim sistemidir.

---

## ❓ 5. “Observation nasıl reasoning’i etkiler?”

### 💬 Soru:
Tool çıktısı (observation) agent kararını nasıl etkiler?

### 🧠 Öğrenilen:
Observation:
- sadece veri değildir
- next action’ı belirler

### 🔥 Kritik anlayış:
Observation = feedback loop’un kalbidir

### 💡 Örnek:
“Yağmur var” → dışarı çıkma kararı değişir

---

## ❓ 6. “ReAct framework nedir?”

### 💬 Soru:
ReAct neyi çözer?

### 🧠 Öğrenilen:
ReAct:
- Reason + Act yaklaşımıdır
- LLM’e sadece düşünme değil aksiyon da öğretir

### 🔥 Kritik anlayış:
ReAct = AI agent mantığının ilk standart formu

---

## ❓ 7. “Agent neden hata yapar?”

### 💬 Soru:
Agent neden yanlış tool seçebilir veya saçmalayabilir?

### 🧠 Öğrenilen:
- kötü prompt
- yanlış tool description
- ambiguity
- loop hataları

### 🔥 Kritik anlayış:
Problem model değil, sistem tasarımıdır

---

# 🧠 Genel Öğrenme Çıktısı

Bu soruların sonunda ulaşılan ana fikir:

> AI Agent = LLM’in, prompt ile yönlendirilerek tool’lar kullanıp observation’larla kendini güncellediği döngüsel karar sistemidir.

---

# 🚀 Not

Bu bölüm zamanla büyüyecek:
- yeni sorular
- production senaryoları
- system design soruları



## TEK AKIŞ ÜZERİNDEN AGENT SİSTEMİ (DEEP DIVE)
🎯 Kullanıcı sorusu:

“İstanbul’da hava nasıl? Yağmur varsa bana ne yapayım öner”

🧩 1. SİSTEM BİLEŞENLERİ

Sistemde 4 ana parça var:

🧠 LLM (reasoning engine)
karar verir
metin üretir
tool seçer ama çalıştırmaz
🛠 Tools (execution layer)
get_weather(city)
suggest_places(type)
dış dünyaya çıkar
gerçek veri döner
⚙️ Orchestrator (Agent runtime)
loop’u çalıştırır
tool çağrısını execute eder
observation’ı LLM’e geri verir
🧾 Prompt (policy layer)
kuralları belirler
tool kullanım şartlarını tanımlar
output formatını zorlar (ReAct / JSON)
🔁 2. REACT LOOP BAŞLIYOR
### 🧠 TUR 1 — LLM karar üretimi
**INPUT:**
user question
tool list
system prompt
**💭 LLM output:**
Thought: Kullanıcı hava durumunu öğrenmek istiyor. get_weather tool'u kullanılmalı.

#### ❓ SORU 1:
“LLM bunu gerçekten anlıyor mu?”

❌ Hayır.

✔ Şunu yapıyor:

prompt pattern matching
tool description similarity
probability selection
### ⚡ ACTION (tool call)
{
  "name": "get_weather",
  "arguments": {
    "city": "İstanbul"
  }
}

#### ❓ SORU 2:
“LLM API çağrısı mı yapıyor?”

❌ Hayır.

✔ Sadece JSON üretir.

API çağrısını yapan:

Orchestrator (runtime)

### ### ⚙️ EXECUTION LAYER
result = get_weather("İstanbul")
**🌐 TOOL RESPONSE:**
{
  "temp": 14,
  "condition": "rain"
}
### 👁 OBSERVATION (LLM’e geri giriş)
Observation: {"temp": 14, "condition": "rain"}

#### ❓ SORU 3:
“Observation neden LLM’e geri veriliyor?”

✔ Çünkü LLM:

state tutmaz
hafızası yoktur
her tur yeniden hesap yapar

👉 observation = state injection

### 🧠 TUR 2 — karar güncelleme
**💭 LLM:**
Thought: Yağmur var. Kapalı mekan önerilmeli.

#### ❓ SORU 4:
“Bunu nereden çıkardı?”

✔ 3 kaynak:

observation: rain
system prompt rule
training pattern (rain → indoor)
### ⚡ ACTION 2
{
  "name": "suggest_places",
  "arguments": {
    "type": "indoor"
  }
}
### ⚙️ EXECUTION
result = ["AVM", "Sinema", "Müze", "Kafe"]
### 👁 OBSERVATION 2
["AVM", "Sinema", "Müze", "Kafe"]
### 🧠 TUR 3 — final decision
**💭 LLM:**
Thought: Yeterli bilgi var. Final answer üretilebilir.
**🎯 FINAL OUTPUT:**
İstanbul’da hava 14°C ve yağmurlu.
Bu yüzden kapalı mekanlar önerilir: AVM, sinema, müze, kafe.

#### ❓ SORU 5:
“LLM nasıl ‘yeterli bilgi’ olduğunu biliyor?”

✔ Bilmez.

Sistem prompt der ki:

“Eğer gerekli tool çağrıları tamamlandıysa Final Answer üret.”

✔ Yani karar mekanizması:

LLM değil
prompt + runtime logic
### 🔁 3. KRİTİK MEKANİZMA (EN ÖNEMLİ KISIM)
Agent aslında 3 şeyi sürekli yapar:
1. Predict next action (LLM)
2. Execute action (runtime)
3. Feed result back (observation)

#### ❓ SORU 6:
“LLM nasıl doğru tool’u seçiyor?”

✔ Şu input’a bakar:

tool descriptions
user intent
training distribution

📌 Bu bir:

classification problem değil
probability ranking problem


#### ❓ SORU 7:
“LLM neden tek seferde çözmüyor?”

✔ Çünkü:

external world yok
verification yok
multi-step reasoning riskli

👉 bu yüzden ReAct loop var

### 🔥 4. REACT’İN GERÇEK ROLÜ

ReAct şunu standardize eder:

Thought → Action → Observation → repeat

#### ❓ SORU 8:
“ReAct LLM’e ne öğretiyor?”

✔ Şunu:

düşünmeyi
aksiyon almayı
sonucu okumayı
tekrar düşünmeyi
### ⚙️ 5. ORCHESTRATOR (EN KRİTİK KATMAN)

LLM sadece şunu üretir:

Thought
Action (JSON)

Ama:

❗ ŞUNLARI LLM YAPMAZ:
tool çalıştırma
API çağrısı
loop kontrolü
stop condition
Orchestrator yapar:
while not done:
    response = llm()
    
    if "tool_call":
        result = run_tool()
        send_observation(result)

    if "final_answer":
        break

#### ❓ SORU 9:
“LLM ne zaman duracağını nasıl biliyor?”

✔ Bilmez.

Durma kararı:

orchestrator + prompt rule

### 🧠 6. ÖZET MODEL
Kullanıcı
   ↓
LLM (plan üretir)
   ↓
Tool seçimi (JSON)
   ↓
Orchestrator (çalıştırır)
   ↓
Observation (veri)
   ↓
LLM (yeniden karar)
   ↓
Loop
   ↓
Final Answer
🔥 EN KRİTİK GERÇEK
❗ LLM = karar motoru
❗ Tool = gerçek dünya
❗ Orchestrator = kontrol sistemi
❗ Observation = state

#### ❓ SON SORU (EN ÖNEMLİ)
“Peki bu sistemde ‘zeka’ nerede?”

✔ Tek bir yerde değil:

LLM → reasoning
prompt → davranış
tools → gerçeklik
loop → problem çözme kapasitesi
🚀 TEK CÜMLE MASTER ANLAM

Agent sistemi, LLM’in tek adımda cevap üretmesi yerine, tool’lar aracılığıyla gerçek dünyadan veri alıp observation ile sürekli state güncelleyerek çok adımlı problem çözmesini sağlayan bir orchestration mimarisidir.
