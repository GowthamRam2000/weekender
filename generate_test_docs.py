"""Generate synthetic Indian legal documents for testing in all supported languages."""

import os
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent / "test_documents"
OUTPUT_DIR.mkdir(exist_ok=True)

# ─── English Documents ──────────────────────────────────────────

docs_en = {
    "employment_contract_en.txt": """EMPLOYMENT AGREEMENT

This Employment Agreement ("Agreement") is made on 15th March 2025 between:
ABC Technologies Pvt. Ltd., having its registered office at Bangalore, Karnataka, India
("Employer")
AND
Rahul Sharma, residing at Mumbai, Maharashtra
("Employee")

1. APPOINTMENT AND DUTIES
The Employer hereby appoints the Employee as Senior Software Engineer. The Employee shall report to the CTO and perform duties as assigned. This appointment is subject to Indian Contract Act, 1872.

2. REMUNERATION
The Employee shall be paid a CTC of Rs 24,00,000 per annum, payable monthly. The salary shall be subject to deduction of Income Tax under the Income Tax Act, 1961, and contribution to Employees Provident Fund (EPF) and Employee State Insurance (ESI) as per applicable laws.

3. NOTICE PERIOD
Either party may terminate this Agreement by giving three (3) months' written notice. During probation period of six (6) months, either party may terminate with one (1) month's notice.

4. CONFIDENTIALITY
The Employee agrees not to disclose any confidential information, trade secrets, or proprietary data of the Employer. This obligation survives termination of employment.

5. INTELLECTUAL PROPERTY
All work product created during the course of employment shall be the sole property of the Employer. The Employee hereby assigns all rights, title, and interest in such work product.

6. GOVERNING LAW
This Agreement shall be governed by the laws of India. Any dispute shall be subject to the jurisdiction of courts in Bangalore, Karnataka.

7. LEAVE POLICY
The Employee is entitled to 24 days of paid annual leave, 12 days of sick leave, and public holidays as per the Karnataka Shops and Establishments Act.

8. NON-COMPETE
For a period of twelve (12) months after termination, the Employee shall not directly or indirectly engage in any business competing with the Employer's business.

IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first written above.

_________________________
For ABC Technologies Pvt. Ltd.

_________________________
Rahul Sharma
""",

    "rent_agreement_en.txt": """RENT AGREEMENT

This Rent Agreement ("Agreement") is executed on 1st January 2025 at Delhi, India.

LANDLORD: Mr. Rajesh Gupta, residing at 42, Lajpat Nagar, New Delhi - 110024
TENANT: Ms. Priya Verma, residing at 15, Saket, New Delhi - 110017

PROPERTY: Flat No. 302, Sunshine Apartments, Sector 12, Dwarka, New Delhi - 110075

1. TERM
This Agreement is for a period of eleven (11) months commencing from 1st January 2025 and ending on 30th November 2025.

2. MONTHLY RENT
The Tenant agrees to pay a monthly rent of Rs 35,000, payable by the 5th of every month. Late payment shall attract a penalty of Rs 500 per day.

3. SECURITY DEPOSIT
The Tenant has paid a security deposit of Rs 70,000 (two months' rent) which shall be refunded at the time of vacating the premises, subject to deductions for damages.

4. LOCK-IN PERIOD
Neither party shall terminate this Agreement before expiry of the lock-in period of six (6) months.

5. STAMP DUTY AND REGISTRATION
This Agreement is executed on a stamp paper of Rs 100 as per the Delhi Stamp Act, and shall be registered with the Sub-Registrar.

6. MAINTENANCE
The Tenant shall pay monthly maintenance charges of Rs 3,000 to the RWA.

7. USE OF PREMISES
The premises shall be used solely for residential purposes.

8. GOVERNING LAW
This Agreement is governed by the laws of India, specifically the Transfer of Property Act, 1882.

_________________________
Rajesh Gupta (Landlord)

_________________________
Priya Verma (Tenant)
""",

    "sale_deed_en.txt": """SALE DEED

This Sale Deed is executed on 10th February 2025 at Pune, Maharashtra, India.

SELLER: Mr. Anand Patil, son of Mr. Ramesh Patil, aged 52 years, residing at 101, Kothrud, Pune - 411038
BUYER: Mrs. Sunita Rao, wife of Mr. Kiran Rao, aged 45 years, residing at 55, Baner, Pune - 411045

PROPERTY: Plot No. 42, Survey No. 128/3, Village Hinjewadi, Taluka Mulshi, District Pune, admeasuring 2,500 sq. ft., bearing CTS No. 452-B, along with the residential building constructed thereon.

1. SALE CONSIDERATION
The Seller agrees to sell and the Buyer agrees to purchase the aforesaid property for a total sale consideration of Rs 1,50,00,000 (Rupees One Crore Fifty Lakhs Only).

2. PAYMENT TERMS
The Buyer has paid Rs 15,00,000 as earnest money. The balance amount of Rs 1,35,00,000 shall be paid through bank loan from State Bank of India.

3. STAMP DUTY
The Buyer shall bear the stamp duty as per the Maharashtra Stamp Act, 1958, estimated at Rs 7,50,000.

4. REGISTRATION
This Sale Deed shall be registered with the Sub-Registrar of Assurances, Pune, within 30 days of execution.

5. MARKET VALUE
The circle rate for the property is Rs 5,500 per sq. ft. as per the Ready Reckoner.

6. POSSESSION
The Seller shall hand over vacant and peaceful possession of the property upon receipt of full consideration.

7. TITLE
The Seller represents that the title to the property is clear, marketable, and free from all encumbrances.

8. RERA
The property is registered under MahaRERA with registration number P52100012345.

IN WITNESS WHEREOF, the parties have set their hands on the date first mentioned.

_________________________
Anand Patil (Seller)

_________________________
Sunita Rao (Buyer)
""",

    "vendor_agreement_en.txt": """VENDOR AGREEMENT

This Vendor Agreement ("Agreement") is entered into on 5th March 2025 at Chennai, Tamil Nadu, India.

BUYER: XYZ Manufacturing Pvt. Ltd., having its registered office at Ambattur Industrial Estate, Chennai - 600058
VENDOR: Global Components Ltd., having its registered office at Guindy, Chennai - 600032

1. SCOPE OF SUPPLY
The Vendor agrees to supply electronic components including PCBs, resistors, capacitors, and semiconductors as per the purchase orders raised by the Buyer.

2. PRICING AND PAYMENT
The rates are fixed for a period of twelve (12) months as per the rate contract annexed hereto. Payment terms: Net 45 days from date of invoice. GST at 18% shall be applicable.

3. DELIVERY
The Vendor shall deliver goods within 7 business days of receiving a purchase order. Delayed delivery shall attract liquidated damages at 0.5% per week.

4. QUALITY ASSURANCE
All goods shall conform to ISO 9001:2015 standards. The Buyer reserves the right to inspect goods before acceptance.

5. INDEMNIFICATION
The Vendor shall indemnify the Buyer against any claims arising from defective products or intellectual property infringement.

6. TERMINATION
Either party may terminate this Agreement with ninety (90) days' written notice. Immediate termination is permissible for material breach.

7. FORCE MAJEURE
Neither party shall be liable for failure to perform due to events beyond reasonable control including acts of God, pandemic, lockdown, or government restrictions.

8. GOVERNING LAW
This Agreement shall be governed by the laws of India. Disputes shall be resolved through arbitration under the Arbitration and Conciliation Act, 1996, with Chennai as the seat.

_________________________
For XYZ Manufacturing Pvt. Ltd.

_________________________
For Global Components Ltd.
""",
}

# ─── Hindi Documents ────────────────────────────────────────────

docs_hi = {
    "employment_contract_hi.txt": """रोजगार अनुबंध

यह रोजगार अनुबंध ("अनुबंध") 15 मार्च 2025 को निम्नलिखित पक्षों के बीच किया गया है:
एबीसी टेक्नोलॉजीज प्राइवेट लिमिटेड, जिसका पंजीकृत कार्यालय बैंगलोर, कर्नाटक, भारत में स्थित है
("नियोक्ता")
और
राहुल शर्मा, निवासी मुंबई, महाराष्ट्र
("कर्मचारी")

1. नियुक्ति और कर्तव्य
नियोक्ता इस अनुबंध द्वारा कर्मचारी को सीनियर सॉफ्टवेयर इंजीनियर के पद पर नियुक्त करता है। कर्मचारी सीटीओ को रिपोर्ट करेगा। यह नियुक्ति भारतीय अनुबंध अधिनियम, 1872 के अधीन है।

2. वेतन
कर्मचारी को वार्षिक सीटीसी रुपये 24,00,000 दी जाएगी, मासिक भुगतान योग्य। वेतन में आयकर अधिनियम, 1961 के तहत आयकर की कटौती और कर्मचारी भविष्य निधि (ईपीएफ) तथा कर्मचारी राज्य बीमा (ईएसआई) का योगदान किया जाएगा।

3. नोटिस अवधि
कोई भी पक्ष इस अनुबंध को तीन (3) महीने के लिखित नोटिस से समाप्त कर सकता है। परिवीक्षा अवधि के दौरान, एक (1) महीने का नोटिस पर्याप्त होगा।

4. गोपनीयता
कर्मचारी नियोक्ता की गोपनीय जानकारी का प्रकटीकरण नहीं करेगा। यह दायित्व नियोक्ता समाप्ति के बाद भी बना रहेगा।

5. बौद्धिक संपदा
नियोक्ता के दौरान बनाए गए सभी कार्य उत्पाद नियोक्ता की एकमात्र संपदा होंगे।

6. नियंत्रण कानून
यह अनुबंध भारत के कानूनों द्वारा शासित होगा।

_________________________
एबीसी टेक्नोलॉजीज प्राइवेट लिमिटेड की ओर से

_________________________
राहुल शर्मा
""",

    "rent_agreement_hi.txt": """किराया अनुबंध

यह किराया अनुबंध 1 जनवरी 2025 को दिल्ली, भारत में निष्पादित किया गया है।

मकान मालिक: श्री राजेश गुप्ता, निवासी 42, लाजपत नगर, नई दिल्ली - 110024
किरायेदार: श्रीमती प्रिया वर्मा, निवासी 15, साकेत, नई दिल्ली - 110017

संपत्ति: फ्लैट नंबर 302, सनशाइन अपार्टमेंट्स, सेक्टर 12, द्वारका, नई दिल्ली - 110075

1. अवधि
यह अनुबंध ग्यारह (11) महीनों की अवधि के लिए है, 1 जनवरी 2025 से शुरू होकर 30 नवंबर 2025 तक।

2. मासिक किराया
किरायेदार प्रति माह रुपये 35,000 का किराया देगा, हर महीने की 5 तारीख तक। विलंबित भुगतान पर रुपये 500 प्रतिदिन का जुर्माना लगेगा।

3. सुरक्षा जमा
किरायेदार ने रुपये 70,000 (दो महीने का किराया) का सुरक्षा जमा दिया है।

4. लॉक-इन अवधि
कोई भी पक्ष छह (6) महीनों की लॉक-इन अवधि समाप्त होने से पहले इस अनुबंध को समाप्त नहीं कर सकता।

5. स्टाम्प ड्यूटी और पंजीकरण
यह अनुबंध दिल्ली स्टाम्प अधिनियम के अनुसार रुपये 100 के स्टाम्प पेपर पर निष्पादित किया गया है।

6. अनुरक्षण
किरायेदार आरडब्ल्यूए को मासिक अनुरक्षण शुल्क रुपये 3,000 देगा।

7. नियंत्रण कानून
यह अनुबंध भारत के कानूनों, विशेष रूप से संपत्ति हस्तांतरण अधिनियम, 1882 द्वारा शासित है।

_________________________
राजेश गुप्ता (मकान मालिक)

_________________________
प्रिया वर्मा (किरायेदार)
""",
}

# ─── Tamil Documents ────────────────────────────────────────────

docs_ta = {
    "employment_contract_ta.txt": """வேலைவாய்ப்பு ஒப்பந்தம்

இந்த வேலைவாய்ப்பு ஒப்பந்தம் ("ஒப்பந்தம்") 15 மார்ச் 2025 அன்று பின்வரும் தரப்பினர்களுக்கு இடையே செய்யப்பட்டுள்ளது:
ABC டெக்னாலஜிஸ் பிரைவேட் லிமிடெட், பெங்களூர், கர்நாடகா, இந்தியா
("முதலாளி")
மற்றும்
ராகுல் சர்மா, மும்பை, மகாராஷ்டிராவில் வசிப்பவர்
("ஊழியர்")

1. நியமனம் மற்றும் கடமைகள்
முதலாளி இந்த ஒப்பந்தத்தின் மூலம் ஊழியரை சீனியர் சாப்ட்வேர் இன்ஜினியராக நியமிக்கிறார். ஊழியர் CTOவிற்கு அறிக்கை செய்வார். இந்த நியமனம் இந்திய ஒப்பந்த சட்டம், 1872ன் கீழ் உள்ளது.

2. ஊதியம்
ஊழியருக்கு ஆண்டு சி.டி.சி ரூ.24,00,000 வழங்கப்படும், மாதாந்திரம் செலுத்தப்படும். ஊதியத்திலிருந்து வருமான வரி சட்டம், 1961ன் கீழ் வருமான வரி கழித்தல் மற்றும் ஊழியர் வருங்கால வைப்பு நிதி (EPF) மற்றும் ஊழியர் மாநில காப்பீடு (ESI) பங்களிப்பு செய்யப்படும்.

3. நோட்டிஸ் காலம்
எந்தவொரு தரப்பும் மூன்று (3) மாதங்களின் எழுத்துப்பூர்வ அறிவிப்புடன் இந்த ஒப்பந்தத்தை ரத்து செய்யலாம். சோதனை காலத்தின் போது, ஒரு (1) மாத நோட்டிஸ் போதுமானது.

4. ரகசியம்
ஊழியர் முதலாளியின் ரகசிய தகவல்களை வெளிப்படுத்த மாட்டார். இந்த கடமை வேலை முடிவுக்குப் பிறகும் தொடரும்.

5. அறிவுசார் சொத்து
வேலையின் போது உருவாக்கப்பட்ட அனைத்து படைப்புகளும் முதலாளியின் சொத்தாக இருக்கும்.

6. ஆளுகை சட்டம்
இந்த ஒப்பந்தம் இந்தியாவின் சட்டங்களால் ஆளப்படும்.

_________________________
ABC டெக்னாலஜிஸ் பிரைவேட் லிமிடெட் சார்பாக

_________________________
ராகுல் சர்மா
""",

    "rent_agreement_ta.txt": """வாடகை ஒப்பந்தம்

இந்த வாடகை ஒப்பந்தம் 1 ஜனவரி 2025 அன்று சென்னை, தமிழ்நாடு, இந்தியாவில் நிறைவேற்றப்பட்டது.

வீட்டு உரிமையாளர்: திரு. ராஜேஷ் குப்தா, 42, லாஜ்பத் நகர், சென்னை - 600024
வாடகைதாரர்: திருமதி. பிரியா வர்மா, 15, சாக்கேத், சென்னை - 600017

சொத்து: அபார்ட்மெண்ட் எண் 302, சன்ஷைன் அபார்ட்மெண்ட்ஸ், செக்டர் 12, அடையார், சென்னை - 600075

1. காலம்
இந்த ஒப்பந்தம் பதினொன்று (11) மாத காலத்திற்கு, 1 ஜனவரி 2025 முதல் 30 நவம்பர் 2025 வரை.

2. மாதாந்திர வாடகை
வாடகைதாரர் மாதம் ரூ.35,000 வாடகை செலுத்த வேண்டும், ஒவ்வொரு மாதமும் 5ஆம் தேதிக்குள். தாமதமான செலுத்துதலுக்கு நாளொன்றுக்கு ரூ.500 அபராதம்.

3. பாதுகாப்பு வைப்பு
வாடகைதாரர் ரூ.70,000 (இரண்டு மாத வாடகை) பாதுகாப்பு வைப்பு செலுத்தியுள்ளார்.

4. பூட்டு-இன் காலம்
ஆறு (6) மாத பூட்டு-இன் காலம் முடியும் வரை எந்த தரப்பும் இந்த ஒப்பந்தத்தை ரத்து செய்ய முடியாது.

5. முத்திரை கடமை மற்றும் பதிவு
இந்த ஒப்பந்தம் தமிழ்நாடு முத்திரை சட்டத்தின் கீழ் ரூ.100 முத்திரை காகிதத்தில் நிறைவேற்றப்பட்டுள்ளது.

6. பராமரிப்பு
வாடகைதாரர் RWAவிற்கு மாதாந்திர பராமரிப்பு கட்டணம் ரூ.3,000 செலுத்த வேண்டும்.

7. ஆளுகை சட்டம்
இந்த ஒப்பந்தம் இந்தியாவின் சட்டங்களால் ஆளப்படுகிறது.

_________________________
ராஜேஷ் குப்தா (வீட்டு உரிமையாளர்)

_________________________
பிரியா வர்மா (வாடகைதாரர்)
""",
}

# ─── Telugu Documents ───────────────────────────────────────────

docs_te = {
    "employment_contract_te.txt": """ఉద్యోగ ఒప్పందం

ఈ ఉద్యోగ ఒప్పందం ("ఒప్పందం") 15 మార్చి 2025న క్రింది పక్షాల మధ్య చేయబడింది:
ABC టెక్నాలజీస్ ప్రైవేట్ లిమిటెడ్, దీని రిజిస్టర్డ్ కార్యాలయం బెంగళూరు, కర్ణాటక, భారతదేశంలో ఉంది
("ఉద్యోగదాత")
మరియు
రాహుల్ శర్మ, ముంబై, మహారాష్ట్రలో నివాసం
("ఉద్యోగి")

1. నియామకం మరియు బాధ్యతలు
ఉద్యోగదాత ఈ ఒప్పందం ద్వారా ఉద్యోగిని సీనియర్ సాఫ్ట్‌వేర్ ఇంజనీర్‌గా నియమిస్తారు. ఉద్యోగి CTOకి నివేదిస్తారు. ఈ నియామకం భారతీయ ఒప్పంద చట్టం, 1872 కింద ఉంటుంది.

2. పారితోషికం
ఉద్యోగికి సంవత్సరానికి రూ.24,00,000 CTC చెల్లించబడుతుంది, నెలవారీగా చెల్లించబడుతుంది. వేతనం నుండి ఆదాయ పన్ను చట్టం, 1961 కింద ఆదాయ పన్ను మరియు ఉద్యోగి భవిష్యత్ నిధి (EPF) మరియు ఉద్యోగి రాష్ట్ర బీమా (ESI) కట్టబడతాయి.

3. నోటీస్ కాలం
ఏ పక్షమైనా మూడు (3) నెలల రాతపూర్వక నోటీస్‌తో ఈ ఒప్పందాన్ని రద్దు చేయవచ్చు. పరీక్షా కాలంలో, ఒక (1) నెల నోటీస్ సరిపోతుంది.

4. గోప్యత
ఉద్యోగి ఉద్యోగదాత యొక్క గోప్య సమాచారాన్ని వెల్లడించరు. ఈ బాధ్యత ఉద్యోగ ముగింపు తర్వాత కూడా కొనసాగుతుంది.

5. బౌద్ధిక ఆస్తి
ఉద్యోగ కాలంలో సృష్టించబడిన అన్ని పనులు ఉద్యోగదాత యొక్క ఏకైక ఆస్తిగా ఉంటాయి.

6. పాలనా చట్టం
ఈ ఒప్పందం భారతదేశ చట్టాలచే పాలించబడుతుంది.

_________________________
ABC టెక్నాలజీస్ ప్రైవేట్ లిమిటెడ్ తరఫున

_________________________
రాహుల్ శర్మ
""",

    "rent_agreement_te.txt": """అద్దె ఒప్పందం

ఈ అద్దె ఒప్పందం 1 జనవరి 2025న హైదరాబాద్, తెలంగాణ, భారతదేశంలో నిర్వహించబడింది.

ఇంటి యజమాని: శ్రీ రాజేష్ గుప్తా, 42, బంజారా హిల్స్, హైదరాబాద్ - 500034
అద్దెదారు: శ్రీమతి ప్రియా వర్మ, 15, జూబ్లీ హిల్స్, హైదరాబాద్ - 500033

ఆస్తి: ఫ్లాట్ సంఖ్య 302, సన్‌షైన్ అపార్ట్‌మెంట్స్, సెక్టార్ 12, మాదాపూర్, హైదరాబాద్ - 500081

1. కాలం
ఈ ఒప్పందం పదకొండు (11) నెలల కాలానికి, 1 జనవరి 2025 నుండి 30 నవంబర్ 2025 వరకు.

2. నెలవారీ అద్దె
అద్దెదారు ప్రతి నెల రూ.35,000 అద్దె చెల్లించాలి, ప్రతి నెల 5వ తేదీలోపు. ఆలస్య చెల్లింపుపై రోజుకు రూ.500 జరిమానా.

3. భద్రతా డిపాజిట్
అద్దెదారు రూ.70,000 (రెండు నెలల అద్దె) భద్రతా డిపాజిట్ చెల్లించారు.

4. లాక్-ఇన్ కాలం
ఆరు (6) నెలల లాక్-ఇన్ కాలం ముగిసేవరకు ఏ పక్షమూ ఈ ఒప్పందాన్ని రద్దు చేయలేదు.

5. స్టాంప్ డ్యూటీ మరియు రిజిస్ట్రేషన్
ఈ ఒప్పందం తెలంగాణ స్టాంప్ చట్టం కింద రూ.100 స్టాంప్ పేపర్‌పై నిర్వహించబడింది.

6. నిర్వహణ
అద్దెదారు RWAకు నెలవారీ నిర్వహణ ఛార్జీలు రూ.3,000 చెల్లించాలి.

7. పాలనా చట్టం
ఈ ఒప్పందం భారతదేశ చట్టాలచే పాలించబడుతుంది.

_________________________
రాజేష్ గుప్తా (ఇంటి యజమాని)

_________________________
ప్రియా వర్మ (అద్దెదారు)
""",
}

# ─── Bengali Documents ──────────────────────────────────────────

docs_bn = {
    "employment_contract_bn.txt": """চাকরির চুক্তি

এই চাকরির চুক্তি ("চুক্তি") 15 মার্চ 2025 তারিখে নিম্নলিখিত পক্ষগুলির মধ্যে সম্পাদিত হয়েছে:
এবিসি টেকনোলজিস প্রাইভেট লিমিটেড, যার নিবন্ধিত কার্যালয় বেঙ্গালুরু, কর্ণাটক, ভারতে অবস্থিত
("নিয়োক্তা")
এবং
রাহুল শর্মা, মুম্বাই, মহারাষ্ট্রে বসবাসকারী
("কর্মচারী")

1. নিয়োগ এবং দায়িত্ব
নিয়োক্তা এই চুক্তির মাধ্যমে কর্মচারীকে সিনিয়র সফটওয়্যার ইঞ্জিনিয়ার হিসাবে নিয়োগ করে। কর্মচারী সিটিওকে রিপোর্ট করবেন। এই নিয়োগ ভারতীয় চুক্তি আইন, 1872 এর অধীনে।

2. বেতন
কর্মচারীকে বার্ষিক সিটিসি রুপি 24,00,000 প্রদান করা হবে, মাসিকভাবে প্রদেয়। বেতন থেকে আয়কর আইন, 1961 অনুযায়ী আয়কর কর্তন এবং কর্মচারী ভবিষ্যৎ তহবিল (EPF) এবং কর্মচারী রাজ্য বীমা (ESI) এর অবদান করা হবে।

3. নোটিশের সময়কাল
যেকোনো পক্ষ তিন (3) মাসের লিখিত নোটিশের মাধ্যমে এই চুক্তিটি বাতিল করতে পারে। পরীক্ষামূলক সময়কালে, এক (1) মাসের নোটিশ যথেষ্ট হবে।

4. গোপনীয়তা
কর্মচারী নিয়োক্তার গোপনীয় তথ্য প্রকাশ করবেন না। এই দায়িত্ব চাকরির সমাপ্তির পরেও বহাল থাকবে।

5. বৌদ্ধিক সম্পত্তি
চাকরিকালীন তৈরি করা সমস্ত কাজের ফলাফল নিয়োক্তার একমাত্র সম্পত্তি হবে।

6. শাসন আইন
এই চুক্তি ভারতের আইন দ্বারা পরিচালিত হবে।

_________________________
এবিসি টেকনোলজিস প্রাইভেট লিমিটেডের পক্ষে

_________________________
রাহুল শর্মা
""",

    "rent_agreement_bn.txt": """ভাড়া চুক্তি

এই ভাড়া চুক্তি 1 জানুয়ারি 2025 তারিখে কলকাতা, পশ্চিমবঙ্গ, ভারতে সম্পাদিত হয়েছে।

বাড়িওয়ালা: শ্রী রাজেশ গুপ্তা, 42, গড়িয়াহাট, কলকাতা - 700019
ভাড়াটিয়া: শ্রীমতি প্রিয়া বর্মা, 15, সল্টলেক, কলকাতা - 700091

সম্পত্তি: ফ্ল্যাট নম্বর 302, সানশাইন অ্যাপার্টমেন্টস, সেক্টর 12, নিউ টাউন, কলকাতা - 700156

1. মেয়াদ
এই চুক্তি এগারো (11) মাসের জন্য, 1 জানুয়ারি 2025 থেকে 30 নভেম্বর 2025 পর্যন্ত।

2. মাসিক ভাড়া
ভাড়াটিয়া প্রতি মাসে রুপি 35,000 ভাড়া দেবেন, প্রতি মাসের 5 তারিখের মধ্যে। বিলম্বিত অর্থপ্রদানের জন্য প্রতিদিন রুপি 500 জরিমানা।

3. নিরাপত্তা জমা
ভাড়াটিয়া রুপি 70,000 (দুই মাসের ভাড়া) নিরাপত্তা জমা দিয়েছেন।

4. লক-ইন সময়কাল
ছয় (6) মাসের লক-ইন সময়কাল শেষ হওয়ার আগে কোনো পক্ষই এই চুক্তি বাতিল করতে পারবে না।

5. স্ট্যাম্প ডিউটি এবং নিবন্ধন
এই চুক্তি পশ্চিমবঙ্গ স্ট্যাম্প আইন অনুযায়ী রুপি 100 স্ট্যাম্প পেপারে সম্পাদিত হয়েছে।

6. রক্ষণাবেক্ষণ
ভাড়াটিয়া RWA-কে মাসিক রক্ষণাবেক্ষণ চার্জ রুপি 3,000 দেবেন।

7. শাসন আইন
এই চুক্তি ভারতের আইন দ্বারা পরিচালিত হয়।

_________________________
রাজেশ গুপ্তা (বাড়িওয়ালা)

_________________________
প্রিয়া বর্মা (ভাড়াটিয়া)
""",
}

# ─── Additional English docs for variety ───────────────────────

docs_en_extra = {
    "nda_en.txt": """NON-DISCLOSURE AGREEMENT

This Non-Disclosure Agreement ("NDA") is made on 20th March 2025 between:
InnovateTech Solutions Pvt. Ltd., Bangalore, India ("Disclosing Party")
AND
Strategic Partners Inc., Mumbai, India ("Receiving Party")

1. DEFINITION OF CONFIDENTIAL INFORMATION
"Confidential Information" means any and all non-public, proprietary, or confidential information disclosed by the Disclosing Party, including but not limited to technical data, know-how, trade secrets, research, product plans, software code, business strategies, customer lists, and financial information.

2. OBLIGATIONS OF RECEIVING PARTY
The Receiving Party agrees to:
(a) Hold all Confidential Information in strict confidence;
(b) Not disclose Confidential Information to any third parties;
(c) Not use Confidential Information for any purpose other than evaluating the business relationship;
(d) Protect Confidential Information with at least the same degree of care used to protect its own confidential information.

3. EXCLUSIONS
This NDA does not apply to information that:
(a) Is or becomes publicly available through no breach of this Agreement;
(b) Was rightfully in the Receiving Party's possession prior to disclosure;
(c) Is independently developed without use of Confidential Information.

4. TERM
This Agreement shall remain in effect for a period of three (3) years from the date of execution.

5. RETURN OF INFORMATION
Upon termination or at the Disclosing Party's request, the Receiving Party shall promptly return or destroy all Confidential Information.

6. GOVERNING LAW
This NDA shall be governed by the laws of India. Disputes shall be resolved through arbitration in Bangalore under the Arbitration and Conciliation Act, 1996.

7. REMEDIES
The parties acknowledge that breach of this Agreement may cause irreparable harm for which monetary damages would be inadequate. The Disclosing Party shall be entitled to seek injunctive relief.

_________________________
For InnovateTech Solutions Pvt. Ltd.

_________________________
For Strategic Partners Inc.
""",

    "partnership_deed_en.txt": """PARTNERSHIP DEED

This Partnership Deed is executed on 1st April 2025 at Jaipur, Rajasthan, India.

PARTNERS:
1. Mr. Vikram Singh, son of Mr. Mahesh Singh, aged 35 years, residing at 101, Malviya Nagar, Jaipur
2. Mr. Arjun Mehta, son of Mr. Ravi Mehta, aged 32 years, residing at 55, C-Scheme, Jaipur

FIRM NAME: Singh & Mehta Associates

1. BUSINESS
The partners shall carry on the business of chartered accountancy, tax consultancy, and financial advisory services.

2. CAPITAL CONTRIBUTION
Vikram Singh shall contribute Rs 10,00,000 as capital.
Arjun Mehta shall contribute Rs 10,00,000 as capital.

3. PROFIT SHARING RATIO
Profits and losses shall be shared equally (50:50) between the partners.

4. DUTIES AND POWERS
Both partners shall actively participate in the business. No partner shall:
(a) Withdraw capital without consent;
(b) Admit a new partner without written consent;
(c) Compromise or refer any dispute to arbitration without consent.

5. BANK ACCOUNT
All firm monies shall be deposited in a bank account in the firm name. Cheques shall be signed by both partners.

6. DISSOLUTION
The partnership may be dissolved by mutual consent or by notice of six (6) months from any partner.

7. GOVERNING LAW
This Deed is governed by the Indian Partnership Act, 1932.

8. REGISTRATION
This Partnership Deed shall be registered with the Registrar of Firms, Jaipur.

IN WITNESS WHEREOF, the partners have set their hands on the date first written above.

_________________________
Vikram Singh

_________________________
Arjun Mehta
""",

    "loan_agreement_en.txt": """LOAN AGREEMENT

This Loan Agreement is executed on 15th February 2025 at Mumbai, Maharashtra, India.

LENDER: HDFC Bank Ltd., having its registered office at HDFC Bank House, Senapati Bapat Marg, Lower Parel, Mumbai - 400013
BORROWER: Mr. Sanjay Kapoor, son of Mr. Ramesh Kapoor, aged 38 years, residing at 202, Bandra West, Mumbai - 400050

1. LOAN AMOUNT
The Lender agrees to provide a term loan of Rs 50,00,000 (Rupees Fifty Lakhs Only) to the Borrower.

2. PURPOSE
The loan is for the purpose of purchase of residential property.

3. INTEREST RATE
The loan shall bear interest at the rate of 8.5% per annum, computed on a reducing balance basis.

4. REPAYMENT
The loan shall be repaid in 240 monthly EMIs of approximately Rs 43,400 each, commencing from 1st April 2025.

5. MORATORIUM
A moratorium period of three (3) months is granted, during which only interest shall be payable.

6. SECURITY
The loan is secured by:
(a) Equitable mortgage of the property being purchased;
(b) Personal guarantee of the Borrower's spouse;
(c) Hypothecation of the Borrower's fixed deposit of Rs 5,00,000.

7. PREPAYMENT
The Borrower may prepay the loan in part or full after completion of 12 months, subject to prepayment charges of 2% on the prepaid amount.

8. DEFAULT
In case of default in payment of three consecutive EMIs, the Lender may recall the entire outstanding amount and enforce security.

9. GOVERNING LAW
This Agreement is governed by the laws of India. The courts in Mumbai shall have exclusive jurisdiction.

_________________________
For HDFC Bank Ltd.

_________________________
Sanjay Kapoor
""",
}

# ─── Combine and write ──────────────────────────────────────────

all_docs = {}
all_docs.update(docs_en)
all_docs.update(docs_en_extra)
all_docs.update(docs_hi)
all_docs.update(docs_ta)
all_docs.update(docs_te)
all_docs.update(docs_bn)

for filename, content in all_docs.items():
    filepath = OUTPUT_DIR / filename
    filepath.write_text(content, encoding="utf-8")
    print(f"Generated: {filepath}")

print(f"\nTotal documents generated: {len(all_docs)}")
print(f"Location: {OUTPUT_DIR}")
