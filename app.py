import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageOps
import io

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="11:11 Mobile", layout="centered") # Mobilde 'centered' daha iyi durur
st.markdown("""
<style>
    .stApp { background-color: #000000; color: #ffffff; }
    h1, h2, h3 { color: #ffffff !important; font-family: sans-serif; letter-spacing: 1px; }
    .stTextInput > label { color: #aaaaaa !important; }
    /* Mobilde inputları büyütelim */
    .stTextInput input { font-size: 18px !important; }
</style>
""", unsafe_allow_html=True)

st.title("◾ 11:11 | Mobile Studio")

# --- FONT YÜKLEME ---
def load_fonts(size_main, size_info):
    try:
        font_header = ImageFont.truetype("Montserrat-Bold.ttf", size_main)
        font_info = ImageFont.truetype("Montserrat-Regular.ttf", size_info)
    except:
        font_header = ImageFont.load_default()
        font_info = ImageFont.load_default()
    return font_header, font_info

# --- 1. KRİTİK BİLGİLER (Direkt Ekranda) ---
st.info("👇 Model Bilgilerini Buraya Gir")
full_name = st.text_input("Model Adı Soyadı", "CAGINSU CAKIROVA")

# --- 2. GÖRSELLER (Direkt Ekranda) ---
with st.expander("📸 Fotoğrafları Yükle", expanded=True):
    p1 = st.file_uploader("1. ANA FOTOĞRAF (Büyük)", type=['jpg', 'png'])
    p2 = st.file_uploader("2. Yan Foto (Üst)", type=['jpg', 'png'])
    p3 = st.file_uploader("3. Yan Foto (Orta)", type=['jpg', 'png'])
    p4 = st.file_uploader("4. Yan Foto (Alt)", type=['jpg', 'png'])

# --- 3. DETAY AYARLARI (Gizlenebilir - 'More' tuşu gibi) ---
with st.expander("⚙️ Ölçüler ve İnce Ayarlar"):
    col1, col2 = st.columns(2)
    with col1:
        height = st.text_input("BOY", "175")
        bust = st.text_input("GÖĞÜS", "85")
        waist = st.text_input("BEL", "60")
    with col2:
        hips = st.text_input("KALÇA", "90")
        shoes = st.text_input("AYAK", "38")
        eyes = st.text_input("GÖZ", "Brown")
        hair = st.text_input("SAÇ", "Brown")
        
    st.divider()
    st.caption("Tasarım Ayarları")
    name_y = st.slider("İsim Yüksekliği", 1000, 1600, 1350)
    name_size = st.slider("İsim Boyutu", 50, 200, 110)
    
    agency_logo = st.file_uploader("Logo (Opsiyonel)", type=["png", "jpg"])
    logo_bg = st.checkbox("Logoya Beyaz Fon Ekle", value=False)

# --- KART OLUŞTURMA MOTORU ---
def create_mobile_card():
    # Fontları yükle
    f_header, f_info = load_fonts(name_size, 32)
    
    W, H = 1200, 1800
    card = Image.new('RGB', (W, H), (0, 0, 0))
    draw = ImageDraw.Draw(card)
    
    # FOTOĞRAF İŞLEME
    def process_img(img_file, target_size):
        if img_file:
            img = Image.open(img_file)
            img = ImageOps.exif_transpose(img)
            img = ImageOps.fit(img, target_size, method=Image.Resampling.LANCZOS)
            img = ImageOps.expand(img, border=4, fill='white')
            return img
        return None

    # Yerleşim
    img1 = process_img(p1, (780, 1250))
    if img1: card.paste(img1, (40, 40))

    side_w, side_h, side_x = 320, 400, 840
    if p2: card.paste(process_img(p2, (side_w, side_h)), (side_x, 40))
    if p3: card.paste(process_img(p3, (side_w, side_h)), (side_x, 465))
    if p4: card.paste(process_img(p4, (side_w, side_h)), (side_x, 890))

    # Logo
    if agency_logo and img1:
        logo = Image.open(agency_logo)
        aspect = logo.width / logo.height
        new_w = 120
        new_h = int(new_w / aspect)
        logo = logo.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        pos_x, pos_y = 60, 60
        
        if logo_bg:
            bg_box = Image.new('RGBA', (new_w + 20, new_h + 20), "white")
            card.paste(bg_box, (pos_x - 10, pos_y - 10))
            card.paste(logo, (pos_x, pos_y), mask=logo if logo.mode=='RGBA' else None)
        else:
            card.paste(logo, (pos_x, pos_y), mask=logo if logo.mode=='RGBA' else None)

    # Yazılar
    draw.text((40, name_y), full_name.upper(), fill="white", font=f_header)
    draw.line([(40, name_y + name_size + 20), (1160, name_y + name_size + 20)], fill="#333333", width=2)

    info_y = name_y + name_size + 50
    col_spacing = 280
    
    draw.text((40, info_y), f"HEIGHT: {height}", fill="#cccccc", font=f_info)
    draw.text((40 + col_spacing, info_y), f"BUST: {bust}", fill="#cccccc", font=f_info)
    draw.text((40 + col_spacing*2, info_y), f"WAIST: {waist}", fill="#cccccc", font=f_info)
    draw.text((40 + col_spacing*3, info_y), f"HIPS: {hips}", fill="#cccccc", font=f_info)
    
    draw.text((40, info_y + 50), f"SHOES: {shoes} | EYES: {eyes} | HAIR: {hair}", fill="#cccccc", font=f_info)
    draw.text((40, 1740), "www.1111casting.com", fill="#666666", font=ImageFont.truetype("Montserrat-Regular.ttf", 24))

    return card

# --- ÇIKTI ---
st.divider()
st.subheader("✨ Set Kartı Önizleme")

if p1 and p2 and p3 and p4:
    with st.spinner('Kart işleniyor...'):
        final_card = create_mobile_card()
        st.image(final_card, use_container_width=True)
        
        buf = io.BytesIO()
        final_card.save(buf, format="JPEG", quality=95)
        st.download_button(
            label="⬇️ KARTI İNDİR (JPG)",
            data=buf.getvalue(),
            file_name=f"1111_{full_name.replace(' ','_')}.jpg",
            mime="image/jpeg",
            use_container_width=True
        )
else:
    st.warning("Kartı oluşturmak için lütfen 4 fotoğrafı da yükle.")
