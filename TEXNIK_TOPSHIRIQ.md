# Texnik Topshiriq (TR) - Shoe Store POS System
## Loyiha nomi: Oyoq kiyim do'koni uchun savdo va omborxona boshqaruv tizimi (POS)

---

### 1. Loyihaning maqsadi va qisqacha tavsifi
Mazkur dasturiy ta'minot oyoq kiyim do'konlari uchun biznes jarayonlarini avtomatlashtirishga qaratilgan bo'lib, tovarlar zaxirasini aniq kuzatish, savdo operatsiyalarini tezkor bajarish (POS), mijozlar bazasini yuritish va biznes analitikasini taqdim etuvchi to'liq (full-stack) veb-ilovadir.

### 2. Foydalanuvchi rollari va huquqlari
Tizimda asosan ikki xil foydalanuvchi huquqi ko'zda tutilgan:
1. **Rahbar / Do'kon egasi (Owner):**
   - Tizimni to'liq boshqaradi.
   - Moliyaviy hisobotlar, sof foyda va sotuvlar tahlilini ko'ra oladi.
   - Ombordagi tovarlarni (brendlar, kategoriyalar, narxlar) tahrirlash, qoshish va o'chirish huquqiga ega.
2. **Sotuvchi (Staff):**
   - Faqat savdo amaliyotlarini (POS) bajaradi.
   - Mijozlar va ombordagi tovarlar qoldig'ini faqat ko'rish va qidirish huquqiga ega.
   - Maxfiy biznes ko'rsatkichlari (sof foyda ko'rsatkichlari) va tizim sozlamalariga kirish ruxsati yo'q.

### 3. Funktsional talablar

#### 3.1. Autentifikatsiya va Xavfsizlik (Authentication)
- Parol himoyasi (Bcrypt) va JWT (JSON Web Token) tokenlari orqali platformaga xavfsiz kirish.
- Foydalanuvchilar sessiyasini boshqarish hamda rollar doirasida menyularni cheklash.

#### 3.2. Omborxona va Zaxiralarni boshqarish (Inventory Management)
- **Tuzilma (Iyerarxiya):** O'lcham, rang va xususiyatlarni to'g'ri hisobga olish uchun ma'lumotlar uch bosqichda saqlanadi: _Brendlar -> Oyoq kiyim turlari (erkaklar, ayollar sport va hz.) -> Aniq bir model._
- **Mahsulot ma'lumotlari:** Narxlar (tan narxi/sotuv narxi), material turi, o'lchami, mavjud miqdori.
- **Real vaqtdagi yangilanish:** Tovar sotilganda, qoldiq darhol kamayadi.
- **Kam qoldiq ogohlantirishi (Low Stock Alerts):** Ma'lum miqdordan kam qolgan tovarlar darhol xabarnoma/vizual belgi bilan ajralib turadi.
- **Yangi kelayotgan tovarlar (New Arrivals):** Hali yetib kelmagan, karvondagi tovarlarni kiritish va kutilayotgan sanasi yetib kelganida uni omborga o'tkazish.

#### 3.3. POS Moduli (Savdo terminali)
- Shtrixkod, nomi yoki kodi bo'yicha mahsulotni tezkor qidirish va savatga qo'shish.
- Chegirmalarni hamda soliq (QQS/GST) tizimini o'z ichiga olgan hisob-kitob.
- Turli to'lov usullarini qayd etish (Naqd, Karta, Onlayn).
- **Chek/Faktura (Invoice):** Xarid uchun maxsus chekni PDF formatida yuklash va printerda chop etish.
- **Kiyib ko'rish (Trial Room):** Xaridor kiyim yoki tuflilarni kiyib ko'rayotganda, bu tovarlarni vaqtincha "Band" (Hold) holatiga o'tkazish, toki boshqa kassirlar ushbu tovar sotilib ketti deb chalg'ib qolmasliklari uchun.

#### 3.4. Mijozlar va Sodiqlik tizimi (CRM)
- Mijozning shaxsiy ma'lumotlari va to'liq xarid tarixini bazada elektron shaklda yuritish.
- Sodiqlik (Loyalty points) ballari, to'plangan bonuslarni kelgusi savdolarda ishlata olish tizimi.

#### 3.5. Analitika va Hisobotlar
- **Boshqaruv paneli (Dashboard):** Bugungi, haftalik va oylik daromad va sotuvlar bo'yicha interaktiv grafiklar tayyorlash.
- **Top tovarlar reytingi:** Qaysi model va brendlar eng yaxshi sotilayotgani bo'yicha axborot.
- Hisobotlarni PDF yoki CSV/Excel formatida eksport qilish imkoniyati.

### 4. Dasturiy ta'minot arxitekturasi va texnologiyalari

#### 4.1. Frontend (Mijoz qismi)
- **React 18 + Vite:** Yuqori tezlikda ishlovchi interfeys.
- **Tailwind CSS:** Responiv (mobil va desktop platformalariga moslashgan) va zamonaviy UI/UX.
- **Axios & React Router:** Server bilan ma'lumot almashish va saxifalar orasida routing.
- **Chart.js:** Ma'lumotlarni grafik vizualizatsiya qilish uchun.

#### 4.2. Backend (Server qismi)
- **Node.js, Express.js:** API larni yaratish uchun ishonchli RESTful API xizmati.
- **MongoDB + Mongoose:** Egiluvchan (NoSQL) hujjatga qaratilgan ma'lumotlar bazasi, ayniqsa kiyim-kechak razmerlari/ranglari ustida tezkor ishlash uchun yaxshi.
- **Multer:** Tovarlar suratini serverga yuklash qismi.

### 5. Ko'rsatkichlar va UX bo'yicha talablar
- Tizim interfeysi juda tez va sezgir bo'lishi kerak.
- Interfeys ko'zni toliqtirmaydigan, professional va clean (toza) ko'rinishda qilinishi shart.
- Asosiy funksiyalarga iloji boricha 2-3 marta sichqonchani bosish (click) orqali yetib borish imkoniyati ta'minlanishi kerak.

### 6. Xavfsizlik shartlari (Security)
- Parollar ochiq matnda elektron bazada saqlanmaydi (Bcrypt heshlash).
- O'tkazilayotgan barcha so'rovlar CORS orqali ruxsat etilgan domenlardan va JSON Web Token ishlatilgan holda o'tishi kerak.
- Bazaga haddan tashqari ko'p samarasiz so'rovlarni jo'natish (DDoS, Brute force) profilaktikasi maqsadida API Rate Limiting ulanishi zarur.

### 7. Loyihani yetkazish
Ushbu tizim qisqa fursatda ishga tushirish (Deploy) ga to'liq tayyor bo'lishi, yo'riqnomalari bilan biriktirilgan va `npm run dev` orqali osongina ishga tushishi lozim. Shuningdek bazani dastlabki demo-ma'lumotlar (`npm run seed`) bilan to'ldirish skripti mavjud bo'lishi kutiladi.
