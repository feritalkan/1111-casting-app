import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageOps
import io

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="11:11 | Bold Edition v5.1", layout="wide")
st.markdown("""
<style>
    .stApp { background-color: #000000; color: #ffffff; }
    h1, h2, h3 { color: #ffffff !important; font-family: sans-serif; letter-spacing: 2px; }
    .stTextInput > label, .stSlider > label, .stCheckbox > label { color: #aaaaaa !important; }
</style>
""", unsafe_allow_html=True)

st.title("◾ 11:11 Casting | BOLD Edition v5.1")

# --- FONT YÜKLEME ---
def load_fonts(size_main, size_info):
    try:
        font_header = ImageFont.truetype("Montserrat-Bold.ttf", size_main)
        font_info = ImageFont.truetype("Montserrat-Regular.ttf", size_info)
    except:
        font_header = ImageFont.load_default()
        font_info = ImageFont.load_default()
        st.warning("⚠️ Font dosyaları (Montserrat) eksik. Varsayılan font kullanılıyor.")
    return font_header, font_info

# --- SIDEBAR: KONTROL PANELİ ---
with st.sidebar:
    st.header("1. MODEL KİMLİĞİ")
    full_name = st.text_input("Ad Soyad (Tamamı)", "CAGINSU CAKIROVA")
    
    with st.expander("Vücut Ölçüleri", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            height = st.text_input("HEIGHT", "175")
            bust = st.text_input("BUST", "85")
            waist = st.text_input("WAIST", "60")
        with col2:
            hips = st.text_input("HIPS", "90")
            shoes = st.text_input("SHOES", "38")
            eyes = st.text_input("EYES", "Brown")
            hair = st.text_input("HAIR", "Brown")
    
    st.header("2. LOGO AYARLARI")
    agency_logo = st.file_uploader("Logo Yükle (PNG)", type=["png", "jpg"])
    logo_size = st.slider("Logo Boyutu", 50, 400, 120)
    st.info("ℹ️ Logo artık ana fotoğrafın sol üstünde duracak.")
    logo_bg = st.checkbox("Logoya Beyaz Arka Plan Ekle", value=False, help="Logo fotoğrafta kayboluyorsa bunu aç")

    st.header("3. YERLEŞİM AYARLARI")
    name_size = st.slider("İsim Boyutu", 50, 200, 110)
    name_y = st.slider("İsim Yükseklik Ayarı", 1000, 1600, 1350)
    
# --- RESİM YÜKLEME ---
st.subheader("Görseller (Otomatik Düzeltmeli)")
col_main, col_side = st.columns([2, 1])
with col_main:
    p1 = st.file_uploader("ANA FOTOĞRAF (Büyük)", type=['jpg', 'png'], key="p1")
with col_side:
    p2 = st.file_uploader("Yan Foto 1 (Üst)", type=['jpg', 'png'], key="p2")
    p3 = st.file_uploader("Yan Foto 2 (Orta)", type=['jpg', 'png'], key="p3")
    p4 = st.file_uploader("Yan Foto 3 (Alt)", type=['jpg', 'png'], key="p4")

# --- KART OLUŞTURMA MOTORU ---
def create_bold_card():
    f_header, f_info = load_fonts(name_size, 32)
    W, H = 1200, 1800
    card = Image.new('RGB', (W, H), (0, 0, 0))
    draw = ImageDraw.Draw(card)
    
    # FOTOĞRAF İŞLEME
    def process_img(img_file, target_size):
        if img_file:
            img = Image.open(img_file)
            img = ImageOps.exif_transpose(img) # Dönme düzeltme
            img = ImageOps.fit(img, target_size, method=Image.Resampling.LANCZOS)
            img = ImageOps.expand(img, border=4, fill='white') # İnce çerçeve
            return img
        return None

    # 1. Ana Fotoğraf Yerleşimi
    img1 = process_img(p1, (780, 1250))
    if img1:
        main_photo_pos = (40, 40)
        card.paste(img1, main_photo_pos)

    # 2. Yan Fotoğraflar
    side_w, side_h = 320, 400
    side_x = 840
    if p2: card.paste(process_img(p2, (side_w, side_h)), (side_x, 40))
    if p3: card.paste(process_img(p3, (side_w, side_h)), (side_x, 465))
    if p4: card.paste(process_img(p4, (side_w, side_h)), (side_x, 890))

    # --- LOGO YERLEŞİMİ (GÜNCELLENDİ) ---
    if agency_logo and img1: # Ana fotoğraf varsa logoyu koy
        logo = Image.open(agency_logo)
        aspect = logo.width / logo.height
        new_w = logo_size
        new_h = int(new_w / aspect)
        logo = logo.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        # YENİ POZİSYON: Ana fotoğrafın sol üst köşesi
        # Fotoğraf (40,40)'ta başlıyor. 20px de içeriden pay verelim (Padding).
        pos_x = 40 + 20
        pos_y = 40 + 20
        
        if logo_bg:
            # Beyaz kutu ekle
            bg_box = Image.new('RGBA', (new_w + 20, new_h + 20), "white")
            card.paste(bg_box, (pos_x - 10, pos_y - 10))
            card.paste(logo, (pos_x, pos_y), mask=logo if logo.mode=='RGBA' else None)
        else:
            # Direkt yapıştır
            card.paste(logo, (pos_x, pos_y), mask=logo if logo.mode=='RGBA' else None)

    # --- TİPOGRAFİ ---
    draw.text((40, name_y), full_name.upper(), fill="white", font=f_header)
    draw.line([(40, name_y + name_size + 20), (1160, name_y + name_size + 20)], fill="#333333", width=2)

    # ÖLÇÜLER
    info_y = name_y + name_size + 50
    col_spacing = 280
    draw.text((40, info_y), f"HEIGHT: {height}", fill="#cccccc", font=f_info)
    draw.text((40 + col_spacing, info_y), f"BUST: {bust}", fill="#cccccc", font=f_info)
    draw.text((40 + col_spacing*2, info_y), f"WAIST: {waist}", fill="#cccccc", font=f_info)
    draw.text((40 + col_spacing*3, info_y), f"HIPS: {hips}", fill="#cccccc", font=f_info)
    
    info_y_2 = info_y + 50
    draw.text((40, info_y_2), f"SHOES: {shoes}", fill="#cccccc", font=f_info)
    draw.text((40 + col_spacing, info_y_2), f"EYES: {eyes}", fill="#cccccc", font=f_info)
    draw.text((40 + col_spacing*2, info_y_2), f"HAIR: {hair}", fill="#cccccc", font=f_info)

    # Web Sitesi
    draw.text((40, 1740), "www.1111casting.com", fill="#666666", font=ImageFont.truetype("Montserrat-Regular.ttf", 24))

    return card

# --- ÇIKTI ---
if p1 and p2 and p3 and p4:
    final_card = create_bold_card()
    col_view, col_action = st.columns([3, 1])
    with col_view:
        st.image(final_card, caption="11:11 Bold Card v5.1", use_container_width=True)
    with col_action:
        st.success("Kart Hazır!")
        buf = io.BytesIO()
        final_card.save(buf, format="JPEG", quality=100)
        st.download_button(
            label="⬇️ İNDİR (JPG)",
            data=buf.getvalue(),
            file_name=f"1111_{full_name.replace(' ','_')}.jpg",
            mime="image/jpeg"
        )
else:
    st.info("Tasarımı görmek için 4 fotoğrafı da yükleyin.")