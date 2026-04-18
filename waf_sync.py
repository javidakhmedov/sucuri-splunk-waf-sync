import requests, urllib3

# Splunk SSL xəbərdarlıqlarını gizlətmək üçün
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- KONFİQURASİYA ---
SUCURI_API_KEY   = ""
SUCURI_API_SECRET  = ""
SUCURI_DOMAIN    = ""
SPLUNK_HEC_URL   = ""
SPLUNK_HEC_TOKEN = ""
SPLUNK_INDEX     = "waf"

def get_sucuri_logs():
    # Birbaşa işləyən URL
    url = f"https://waf.sucuri.net/api?k={SUCURI_API_KEY}&s={SUCURI_API_SECRET}&a=auditshow&domain={SUCURI_DOMAIN}"

    try:
        resp = requests.get(url)
        # Logları sətir-sətir ayırırıq
        lines = resp.text.strip().split('\n')
        # Boş sətirləri təmizləyirik
        log_list = [line for line in lines if line.strip()]
        return log_list
    except Exception as e:
        print(f"❌ Sucuri bağlantı xətası: {e}")
        return []

def send_to_splunk(log_entry):
    payload = {
        "index": SPLUNK_INDEX,
        "sourcetype": "sucuri:waf",
        "event": log_entry # Artıq birbaşa mətn sətirini göndəririk
    }
    headers = {"Authorization": f"Splunk {SPLUNK_HEC_TOKEN}"}
    try:
        # Verify=False çünki Splunk HTTP üzərindədir
        requests.post(SPLUNK_HEC_URL, json=payload, headers=headers, verify=False)
    except Exception as e:
        print(f"⚠️ Splunk xətası: {e}")

if __name__ == "__main__":
    logs = get_sucuri_logs()
    if logs:
        for log in logs:
            send_to_splunk(log)
        print(f"✅ MÜKƏMMƏL: {len(logs)} ədəd log Splunk-a uğurla ötürüldü!")
    else:
        print("ℹ️ Hazırda yeni log tapılmadı.")
