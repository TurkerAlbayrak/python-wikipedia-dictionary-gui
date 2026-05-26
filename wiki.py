import requests
import json
import os
import tkinter as tk
from tkinter import messagebox, scrolledtext

CACHE_FILE = "wiki_cache.json"


# -------------------------
# CACHE
# -------------------------
def load_cache():
    if not os.path.exists(CACHE_FILE):
        return {}
    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_cache(cache):
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=4, ensure_ascii=False)


# -------------------------
# WIKIPEDIA SEARCH
# -------------------------
def search_wikipedia(query):
    url = "https://en.wikipedia.org/w/api.php"

    params = {
        "action": "opensearch",
        "search": query,
        "limit": 1,
        "namespace": 0,
        "format": "json"
    }

    headers = {
        "User-Agent": "Mozilla/5.0 WikiApp/1.0"
    }

    try:
        res = requests.get(url, params=params, headers=headers, timeout=10)

        if res.status_code != 200:
            return None

        data = res.json()

        if not data or not data[1]:
            return None

        return data[1][0]

    except:
        return None


# -------------------------
# SUMMARY FETCH
# -------------------------
def fetch_summary(title):
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}"

    headers = {
        "User-Agent": "Mozilla/5.0 WikiApp/1.0"
    }

    try:
        res = requests.get(url, headers=headers, timeout=10)

        if res.status_code != 200:
            return None

        data = res.json()

        # 🔥 DISAMBIGUATION FIX
        if data.get("type") == "disambiguation":
            # Wikipedia "car" gibi gerçek sayfayı önerir
            alt_url = data.get("content_urls", {}).get("desktop", {}).get("page")

            # URL'den title çıkar
            if alt_url:
                title = alt_url.split("/")[-1]

                res2 = requests.get(
                    f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}",
                    headers=headers
                )

                if res2.status_code == 200:
                    data = res2.json()

        return {
            "title": data.get("title"),
            "extract": data.get("extract"),
            "url": data.get("content_urls", {}).get("desktop", {}).get("page")
        }

    except Exception as e:
        print("Hata:", e)
        return None


# -------------------------
# GUI APP
# -------------------------
class WikiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🌐 Offline Wikipedia Reader")
        self.root.geometry("800x600")

        self.cache = load_cache()

        # Input
        self.label = tk.Label(root, text="Wikipedia Arama:", font=("Arial", 12))
        self.label.pack(pady=5)

        self.entry = tk.Entry(root, width=50, font=("Arial", 12))
        self.entry.pack(pady=5)

        # Buttons
        self.search_btn = tk.Button(root, text="Ara", command=self.search)
        self.search_btn.pack(pady=5)

        self.cache_btn = tk.Button(root, text="Cache Listele", command=self.show_cache)
        self.cache_btn.pack(pady=5)

        # Output
        self.text = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=90, height=25)
        self.text.pack(pady=10)

    # -------------------------
    # SEARCH ACTION
    # -------------------------
    def search(self):
        query = self.entry.get().strip()

        if not query:
            messagebox.showwarning("Hata", "Bir şey yaz!")
            return

        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, "🔎 Aranıyor...\n")

        title = search_wikipedia(query)

        if not title:
            self.text.insert(tk.END, "❌ Sonuç bulunamadı.\n")
            return

        self.text.insert(tk.END, f"\n📄 Bulunan: {title}\n\n")

        # CACHE CHECK
        if title in self.cache:
            self.text.insert(tk.END, "📦 CACHE'DEN:\n\n")
            self.text.insert(tk.END, self.cache[title]["extract"])
            return

        # FETCH ONLINE
        data = fetch_summary(title)

        if not data:
            self.text.insert(tk.END, "❌ Veri alınamadı.\n")
            return

        self.cache[title] = data
        save_cache(self.cache)

        self.text.insert(tk.END, "🌍 ONLINE VERİ:\n\n")
        self.text.insert(tk.END, data["extract"])

    # -------------------------
    # SHOW CACHE
    # -------------------------
    def show_cache(self):
        self.text.delete("1.0", tk.END)

        if not self.cache:
            self.text.insert(tk.END, "Cache boş.")
            return

        self.text.insert(tk.END, "📦 CACHE İÇERİĞİ:\n\n")

        for title in self.cache:
            self.text.insert(tk.END, f"- {title}\n")


# -------------------------
# RUN
# -------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = WikiApp(root)
    root.mainloop()
