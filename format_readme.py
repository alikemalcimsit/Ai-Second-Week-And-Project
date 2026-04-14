import re

with open('README.md', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Remove the appended image gallery at the end
text = re.sub(r'## 🎨 Görsel Kaynaklar.*?EOF\n?', '', text, flags=re.DOTALL)
text = re.sub(r'---+\s*## 🎨 Görsel Kaynaklar.*$', '', text, flags=re.DOTALL)

# Insert images
img_placements = {
    '## 4. AGENT TANIMI': '## 4. AGENT TANIMI (BURASI İLK "WOW" NOKTASI)\n\n> 🖼️ **Görsel Açıklaması:** Bu görselde Agent\'ın bir "Reasoning Engine" (Muhakeme Motoru) olarak nasıl konumlandığı ve dış araçları (Toolkit) nasıl kullandığı gösterilmektedir.\n\n![Agent ve Toolkit Mimarisi](img/Ekran%20Resmi%202026-04-14%2012.23.44.png)\n\n> 🖼️ **Görsel Açıklaması:** Geleneksel "Chain" (Zincir) yapısı geliştiricinin belirlediği sabit bir akışta ilerlerken, "Agent" yapısında kontrol akışını LLM\'in kendisi belirler.\n\n![Chain vs Agent Karşılaştırması](img/Ekran%20Resmi%202026-04-14%2012.23.56.png)\n',
    '## 6. AGENT LOOP': '## 6. AGENT LOOP (ASIL KIRILMA NOKTASI)\n\n> 🖼️ **Görsel Açıklaması:** Agent Loop\'un temel kalbi: Soru (Query) gelir, LLM düşünür (Thought), eyleme karar verir (Action/Tool), aracı çalıştırıp sonucu gözlemler (Observation) ve yetecek veriyi toplayana kadar bu döngü (Loop) sürer.\n\n![Agent Döngüsü (Reasoning Engine)](img/Ekran%20Resmi%202026-04-14%2012.24.55.png)\n',
    '## 7. REACT FRAMEWORK': '## 7. REACT FRAMEWORK (TEORİ TEMELİ)\n\n> 🖼️ **Görsel Açıklaması:** hwchase17/react isimli meşhur prompt template. ReAct (Reason + Act) şemasının LLM\'e sistem promptu olarak nasıl verildiğini (Thought, Action, Observation sıralaması) gösterir.\n\n![ReAct Prompt Yapısı](img/Ekran%20Resmi%202026-04-14%2012.25.02.png)\n',
    '## 8. TOOL CALLING vs FUNCTION CALLING': '## 8. TOOL CALLING vs FUNCTION CALLING (MODERN DÜNYA)\n\n> 🖼️ **Görsel Açıklaması:** Tool Calling sürecinde, modelin ürettiği düz metin (format string) bir parser yardımıyla parse edilirken standartlaşmanın (JSON vb.) ve function calling\'in hayatı nasıl kolaylaştırdığı gösteriliyor.\n\n![Tool Format Parsing](img/Ekran%20Resmi%202026-04-14%2012.27.31.png)\n',
    '## 10. LANGCHAIN NE YAPAR': '## 10. LANGCHAIN NE YAPAR?\n\n> 🖼️ **Görsel Açıklaması:** LangChain\'in sağladığı soyutlama katmanları (Layer 0, Layer 1, Layer 2). En temelde "create_agent" gibi en üst seviye fonksiyonlardan, en alt seviyedeki raw ReAct prompt string\'ine kadar inen hiyerarşiyi gösterir.\n\n![LangChain Soyutlama Katmanları](img/Ekran%20Resmi%202026-04-14%2013.22.00.png)\n\n![LangChain Katman Detayları](img/Ekran%20Resmi%202026-04-14%2013.22.03.png)\n'
}

for k, v in img_placements.items():
    text = re.sub(r'(' + re.escape(k) + r'[^\n]*)', v, text, count=1)

# Format simple text block as code blocks where needed (fixing github preview issues)
# E.g. raw "text" or "python" in the beginning of lines that are clearly code blocks but missing backticks.
text = re.sub(r'^text\n(.*?)\n(?=^[A-ZÖÇŞIĞÜa-zöçşığıü#]|\n\n)', r'```text\n\1\n```\n', text, flags=re.MULTILINE|re.DOTALL)
text = re.sub(r'^python\n(.*?)\n(?=^[A-ZÖÇŞIĞÜa-zöçşığıü#]|\n\n)', r'```python\n\1\n```\n', text, flags=re.MULTILINE|re.DOTALL)
text = re.sub(r'^json\n(.*?)\n(?=^[A-ZÖÇŞIĞÜa-zöçşığıü#]|\n\n)', r'```json\n\1\n```\n', text, flags=re.MULTILINE|re.DOTALL)

# Format the TEK AKIŞ section properly
tek_akis_fixes = [
    ('🧠 TUR 1 — LLM karar üretimi', '### 🧠 TUR 1 — LLM karar üretimi'),
    ('INPUT:', '**INPUT:**'),
    ('💭 LLM output:', '**💭 LLM output:**'),
    ('❓ SORU 1:', '\n#### ❓ SORU 1:'),
    ('⚡ ACTION (tool call)', '### ⚡ ACTION (tool call)'),
    ('⚙️ EXECUTION LAYER', '### ⚙️ EXECUTION LAYER'),
    ('🌐 TOOL RESPONSE:', '**🌐 TOOL RESPONSE:**'),
    ('👁 OBSERVATION (LLM’e geri giriş)', '### 👁 OBSERVATION (LLM’e geri giriş)'),
    ('🧠 TUR 2 — karar güncelleme', '### 🧠 TUR 2 — karar güncelleme'),
    ('💭 LLM:', '**💭 LLM:**'),
    ('❓ SORU 4:', '\n#### ❓ SORU 4:'),
    ('⚡ ACTION 2', '### ⚡ ACTION 2'),
    ('⚙️ EXECUTION', '### ⚙️ EXECUTION'),
    ('👁 OBSERVATION 2', '### 👁 OBSERVATION 2'),
    ('🧠 TUR 3 — final decision', '### 🧠 TUR 3 — final decision'),
    ('🎯 FINAL OUTPUT:', '**🎯 FINAL OUTPUT:**'),
    ('❓ SORU 5:', '\n#### ❓ SORU 5:'),
    ('❓ SORU 2:', '\n#### ❓ SORU 2:'),
    ('❓ SORU 3:', '\n#### ❓ SORU 3:'),
    ('❓ SORU 6:', '\n#### ❓ SORU 6:'),
    ('❓ SORU 7:', '\n#### ❓ SORU 7:'),
    ('❓ SORU 8:', '\n#### ❓ SORU 8:'),
    ('❓ SORU 9:', '\n#### ❓ SORU 9:'),
    ('❓ SON SORU (EN ÖNEMLİ)', '\n#### ❓ SON SORU (EN ÖNEMLİ)'),
    ('🔁 3. KRİTİK MEKANİZMA (EN ÖNEMLİ KISIM)', '### 🔁 3. KRİTİK MEKANİZMA (EN ÖNEMLİ KISIM)'),
    ('🔥 4. REACT’İN GERÇEK ROLÜ', '### 🔥 4. REACT’İN GERÇEK ROLÜ'),
    ('⚙️ 5. ORCHESTRATOR (EN KRİTİK KATMAN)', '### ⚙️ 5. ORCHESTRATOR (EN KRİTİK KATMAN)'),
    ('🧠 6. ÖZET MODEL', '### 🧠 6. ÖZET MODEL')
]

for old, new in tek_akis_fixes:
    text = text.replace(old, new)

# Write back
with open('README.md', 'w', encoding='utf-8') as f:
    f.write(text)
