import streamlit as st
import string
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

# Configuration de la page du site
st.set_page_config(page_title="OSINT Multi-Pseudos", page_icon="🔍")

st.title("🔍 Recherche Multi-Pseudos OSINT")
st.write("Génère des variantes et trouve les profils actifs instantanément.")

def generate_crack_combinations(base_username):
    combinations = [base_username]
    for i in range(21):
        combinations.append(f"{base_username}{i}")
        combinations.append(f"{base_username}_{i}")
    for letter in string.ascii_lowercase:
        combinations.append(f"{base_username}{letter}")
        combinations.append(f"{base_username}_{letter}")
    return combinations

def check_single_url(platform, url_template, user, headers):
    url = url_template.format(user)
    try:
        response = requests.head(url, headers=headers, timeout=3, allow_redirects=True)
        if response.status_code == 200:
            if platform in ["TikTok", "Snapchat", "CapCut"]:
                check_get = requests.get(url, headers=headers, timeout=3)
                content = check_get.text.lower()
                if "not-found" in content or "failed to find" in content or "user-not-found" in content:
                    return None
            return platform, url
    except Exception:
        pass
    return None

# Interface Web
base_user = st.text_input("Entrez le pseudo de base (ex: ketsu) :", "").strip()

if st.button("Lancer la recherche"):
    if not base_user:
        st.error("Veuillez entrer un pseudo.")
    else:
        all_combinations = generate_crack_combinations(base_user)
        st.info(f"Analyse de {len(all_combinations)} variantes en cours...")
        
        sites_templates = {
            "CapCut": "https://www.capcut.com/@{}",
            "YouTube": "https://www.youtube.com/@{}",
            "Snapchat": "https://www.snapchat.com/add/{}",
            "TikTok": "https://www.tiktok.com/@{}",
            "GitHub": "https://github.com/{}",
            "Twitch": "https://www.twitch.tv/{}",
            "Reddit": "https://www.reddit.com/user/{}/",
            "Pinterest": "https://www.pinterest.com/{}/",
            "Spotify": "https://open.spotify.com/user/{}",
            "Steam": "https://steamcommunity.com/id/{}",
            "SoundCloud": "https://soundcloud.com/{}",
            "Roblox": "https://www.roblox.com/user.aspx?username={}",
            "Linktree": "https://linktr.ee/{}"
        }

        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        tasks = [(p, u, usr) for usr in all_combinations for p, u in sites_templates.items()]
        
        results_found = False
        
        with ThreadPoolExecutor(max_workers=30) as executor:
            futures = [executor.submit(check_single_url, p, u, usr, headers) for p, u, usr in tasks]
            for future in as_completed(futures):
                result = future.result()
                if result:
                    platform, url = result
                    st.success(f"🎯 **[{platform}]** trouvé ! [Ouvrir le profil]({url})")
                    results_found = True
                    
        if not results_found:
            st.warning("Aucun compte trouvé pour ces variantes.")
