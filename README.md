# 🗳️ Gorakhpur Zone Rajneeti Brief

Har subah **6:37 baje (IST)** Gorakhpur, Deoria, Kushinagar aur Maharajganj ki pichle 24 ghante ki rajneetik khabron ka brief **apne aap aapke Telegram channel par** post hota hai. Subscribers bas channel join karte hain.

- **Poori tarah FREE:** GitHub Actions + Google News RSS + Google Gemini ki free API key + Telegram. Koi card nahi chahiye.
- Claude ke bahar chalta hai, aapka laptop band rahe tab bhi.
- Khabrein Google News se aati hain (Hindi aur English), aur Gemini unme se rajneetik khabrein chunkar Hinglish brief banata hai.
- Gemini kisi din na chale to bhi rajneetik headlines ki list channel par chali jaati hai.
- Har din ka brief `briefs/` folder mein archive bhi hota hai.

---

## Setup (lagbhag 15 minute, ek baar)

### 1. Telegram channel aur bot
1. Telegram mein **@BotFather** kholo, `/newbot` bhejo, naam do, aur jo **token** mile (jaise `123456:ABC...`) use save kar lo.
2. Ek **public channel** banao, jaise `@gorakhpur_rajneeti`.
3. Bot ko channel ka **admin** banao, "Post messages" permission ke saath:
   - **Android:** Channel kholo → upar **channel ke naam** par tap karo → upar daayein **✏️ (pencil)** → **Administrators** → **Add Admin** → search mein bot ka username likho (jaise `gkp_brief_bot`) → bot chuno → "Post Messages" ON rakho → **✓ / Save**.
   - **iPhone:** Channel kholo → upar channel ke naam par tap karo → upar daayein **Edit** → **Administrators** → **Add Admin** → bot ka username search karo → "Post Messages" ON → **Done**.
   - **Computer (Telegram Desktop):** Channel kholo → upar daayein **⋮ (teen dot)** → **Manage Channel** → **Administrators** → **Add Administrator** → bot search karo → **Save**.
   - Settings tabhi dikhegi jab aap channel ke **owner** ho, yaani channel aapne khud banaya ho. Kisi aur ke channel mein ye option nahi aata.
   - Bot search mein na mile to pehle **Subscribers → Add Subscribers** se bot ko jodo, phir uspar tap karke **Promote to Admin** chuno.
   - Bot ka username wahi hai jo BotFather ne diya tha. Uske aakhir mein `bot` hota hai.
4. Aapka `TELEGRAM_CHAT_ID` = `@gorakhpur_rajneeti` (channel ka username, `@` ke saath).

### 2. Gemini API key (free, bina card)
1. https://aistudio.google.com kholo aur apne Google (Gmail) account se login karo.
2. Baayein menu mein ya upar **Get API key** dabao, phir **Create API key** chuno.
3. Key copy karo (`AIza...` se shuru hoti hai). **Billing chalu mat karna.** Bina billing ke ye free tier par chalti hai aur koi charge nahi lagta.
4. Ye key password jaisi hai, kisi ke saath share mat karo.

### 3. GitHub repo
1. https://github.com par ek naya repo banao (private bhi chalega).
2. Is folder ki saari files upload karo, jisme `.github/workflows/daily-brief.yml` bhi ho.
3. Repo → **Settings → Secrets and variables → Actions → New repository secret** mein teen secrets daalo:
   | Name | Value |
   |---|---|
   | `GEMINI_API_KEY` | `AIza...` |
   | `TELEGRAM_BOT_TOKEN` | BotFather wala token |
   | `TELEGRAM_CHAT_ID` | `@gorakhpur_rajneeti` |
4. (Optional) **Variables** tab mein `GEMINI_MODEL` set karke model badal sakte ho. Default `gemini-2.5-flash` hai. Agar Google ye model band kar de, to AI Studio mein dikhne wala koi naya "flash" model naam yahan daal do.

### 4. Test karo
Repo → **Actions** tab → "Daily Gorakhpur Rajneeti Brief" → **Run workflow**. 2-5 minute mein brief channel par aa jayega. Iske baad ye roz apne aap chalega.

---

## Badlaav kaise karein
- **Samay:** `.github/workflows/daily-brief.yml` mein `cron` badlo. Ye UTC mein hai, IST = UTC + 5:30. Udaharan: `"30 2 * * *"` = 8:00 AM IST.
- **Kaunsi khabrein khojni hain:** `brief.py` mein `QUERIES` list mein search shabd jodo ya hatao.
- **Brief ka format:** `brief.py` mein `PROMPT` text edit karo.
- **Local test (bina Telegram):**
  ```bash
  pip install -r requirements.txt
  export GEMINI_API_KEY=AIza...
  DRY_RUN=1 python brief.py
  ```

## Kharcha
- GitHub Actions, Google News RSS aur Telegram: free.
- Gemini: roz sirf **1 request** jaati hai, jo free tier ki seema se bahut kam hai. Billing chalu na karo to koi charge nahi lagta. Google free tier ke niyam badal sakta hai, isliye kabhi Gemini error de to bhi headlines wali list channel par chali jayegi.

## Dhyan dein
- Brief AI se banta hai aur sirf headlines par aadharit hai, isliye kabhi galti ho sakti hai. Public channel ke description mein likh dein ki "AI-generated brief, sources link mein dekhein".
- Free tier mein Google aapke prompt ka istemaal apne models sudharne ke liye kar sakta hai. Yahan sirf public news headlines jaati hain, isliye ye theek hai.
- GitHub agar repo par 60 din tak koi activity na dekhe to scheduled workflow band kar deta hai. Archive commit roz hota hai, isliye ye aam taur par active rehta hai.
