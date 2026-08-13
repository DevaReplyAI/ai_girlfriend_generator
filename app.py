import uuid
import random
import base64

from pathlib import Path
from io import BytesIO

import requests
import streamlit as st
from PIL import Image, ImageDraw, ImageFont


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Create Your AI Girlfriend",
    page_icon="💗",
    layout="centered",
    initial_sidebar_state="collapsed",
)


# ============================================================
# PRIVATE CONFIG
# Values come from Streamlit Secrets.
#
# secrets.toml:
#
# AI_API_URL = "https://your-private-api-url"
# AI_ACCESS_TOKEN = "your-secret-token"
# ============================================================

try:
    AI_API_URL = st.secrets["AI_API_URL"]
    AI_ACCESS_TOKEN = st.secrets["AI_ACCESS_TOKEN"]
except Exception:
    st.error("The app is not configured correctly.")
    st.stop()


# ============================================================
# ASSETS
# ============================================================

ASSET_DIR = Path(__file__).parent / "assets"


# ============================================================
# SESSION ID
# ============================================================

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())


# ============================================================
# FEATURE OPTIONS
# ============================================================

FEATURES = {

    "face": {
        "title": "💗 Face Shape",
        "subtitle": "Choose her face shape",
        "options": [
            "oval",
            "round",
            "heart",
            "square",
        ],
    },

    "eyes": {
        "title": "👁️ Eyes",
        "subtitle": "Choose her eyes",
        "options": [
            "almond",
            "round",
            "cat_eye",
            "upturned",
        ],
    },

    "nose": {
        "title": "👃 Nose",
        "subtitle": "Choose her nose",
        "options": [
            "straight",
            "button",
            "small",
            "defined",
        ],
    },

    "lips": {
        "title": "👄 Lips",
        "subtitle": "Choose her lips",
        "options": [
            "natural",
            "full",
            "cupid",
            "soft",
        ],
    },

    "hair": {
        "title": "💇‍♀️ Hair",
        "subtitle": "Choose her hairstyle",
        "options": [
            "straight",
            "wavy",
            "curly",
            "bob",
        ],
    },

    "skin": {
        "title": "🎨 Skin Tone",
        "subtitle": "Choose her natural skin tone",
        "options": [
            "fair",
            "wheatish",
            "brown",
            "deep_brown",
        ],
    },

    "body": {
        "title": "🧍‍♀️ Body Shape",
        "subtitle": "Choose her natural body shape",
        "options": [
            "slim",
            "petite",
            "curvy",
            "fuller",
        ],
    },

    "hands": {
        "title": "🤲 Hands",
        "subtitle": "Choose her hand shape",
        "options": [
            "small_delicate",
            "slim_fingers",
            "long_fingers",
            "full_natural",
        ],
    },

    "legs": {
        "title": "🦵 Legs",
        "subtitle": "Choose her natural leg shape",
        "options": [
            "slim",
            "long_slim",
            "curvy",
            "fuller",
        ],
    },

    "outfit": {
        "title": "👗 Outfit",
        "subtitle": "Choose her style",
        "options": [
            "casual",
            "traditional",
            "streetwear",
            "formal",
        ],
    },
}


# ============================================================
# DISPLAY NAMES
# ============================================================

DISPLAY_NAMES = {

    "face": {
        "oval": "Oval",
        "round": "Round",
        "heart": "Heart",
        "square": "Square",
    },

    "eyes": {
        "almond": "Almond",
        "round": "Round",
        "cat_eye": "Cat Eye",
        "upturned": "Upturned",
    },

    "nose": {
        "straight": "Straight",
        "button": "Button",
        "small": "Small",
        "defined": "Defined",
    },

    "lips": {
        "natural": "Natural",
        "full": "Full",
        "cupid": "Cupid Bow",
        "soft": "Soft",
    },

    "hair": {
        "straight": "Straight",
        "wavy": "Wavy",
        "curly": "Curly",
        "bob": "Bob",
    },

    "skin": {
        "fair": "Fair",
        "wheatish": "Wheatish",
        "brown": "Brown",
        "deep_brown": "Deep Brown",
    },

    "body": {
        "slim": "Slim",
        "petite": "Petite",
        "curvy": "Curvy",
        "fuller": "Fuller",
    },

    "hands": {
        "small_delicate": "Small & Delicate",
        "slim_fingers": "Slim Fingers",
        "long_fingers": "Long Fingers",
        "full_natural": "Full / Natural",
    },

    "legs": {
        "slim": "Slim",
        "long_slim": "Long & Slim",
        "curvy": "Curvy",
        "fuller": "Fuller",
    },

    "outfit": {
        "casual": "Casual",
        "traditional": "Traditional",
        "streetwear": "Streetwear",
        "formal": "Formal",
    },
}


# ============================================================
# SESSION STATE
# ============================================================

if "selections" not in st.session_state:

    st.session_state.selections = {}

    for category, data in FEATURES.items():

        st.session_state.selections[category] = (
            data["options"][0]
        )


# ============================================================
# MOBILE-FIRST STYLING
# ============================================================

st.markdown(
    """
<style>

/* ------------------------------
   Hide unnecessary Streamlit UI
   ------------------------------ */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header {
    visibility: hidden;
}


/* ------------------------------
   Page
   ------------------------------ */

.stApp {
    background: #ffffff;
}

.block-container {
    width: 100% !important;
    max-width: 620px !important;
    padding-top: 12px !important;
    padding-left: 10px !important;
    padding-right: 10px !important;
    padding-bottom: 50px !important;
}


/* ------------------------------
   Hero
   ------------------------------ */

.hero {
    text-align: center;
    padding: 8px 6px 22px;
}

.hero-icon {
    font-size: 42px;
    line-height: 1;
}

.hero-title {
    font-size: 36px;
    line-height: 1.05;
    font-weight: 900;
    margin-top: 7px;

    background: linear-gradient(
        135deg,
        #ff3f81,
        #9b51ff
    );

    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-subtitle {
    color: #777;
    font-size: 14px;
    line-height: 1.4;
    margin-top: 9px;
}


/* ------------------------------
   Progress
   ------------------------------ */

.progress-box {
    background: #fff4f8;
    border: 1px solid #ffd6e5;
    border-radius: 16px;
    padding: 10px 12px;
    text-align: center;
    margin-bottom: 18px;
}

.progress-text {
    color: #ff3f81;
    font-size: 13px;
    font-weight: 800;
}


/* ------------------------------
   Category headers
   ------------------------------ */

.category-title {
    font-size: 21px;
    font-weight: 850;
    margin-top: 27px;
    color: #202020;
}

.category-subtitle {
    font-size: 12px;
    color: #888;
    margin-top: 2px;
    margin-bottom: 9px;
}


/* ------------------------------
   Card labels
   ------------------------------ */

.card-label {
    text-align: center;
    font-size: 14px;
    font-weight: 800;
    margin-top: 3px;
    margin-bottom: 3px;
}


/* ------------------------------
   Buttons
   ------------------------------ */

.stButton > button {
    min-height: 44px !important;
    border-radius: 12px !important;
    font-size: 14px !important;
    font-weight: 800 !important;
}


/* ------------------------------
   Generate area
   ------------------------------ */

.generate-area {
    text-align: center;
    padding-top: 30px;
}

.generate-title {
    font-size: 21px;
    font-weight: 850;
}

.generate-subtitle {
    font-size: 13px;
    color: #888;
    margin-top: 3px;
    margin-bottom: 13px;
}


/* ------------------------------
   Result
   ------------------------------ */

.result-title {
    text-align: center;
    font-size: 28px;
    font-weight: 900;
    margin-top: 25px;
}

.result-subtitle {
    text-align: center;
    color: #777;
    font-size: 13px;
    margin-bottom: 14px;
}


/* ------------------------------
   Small phones
   ------------------------------ */

@media (max-width: 380px) {

    .block-container {
        padding-left: 7px !important;
        padding-right: 7px !important;
    }

    .hero-title {
        font-size: 31px;
    }

    .category-title {
        font-size: 20px;
    }

    .card-label {
        font-size: 13px;
    }
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# HERO
# ============================================================

st.markdown(
    """
<div class="hero">

<div class="hero-icon">💗</div>

<div class="hero-title">
Create Your AI Girlfriend
</div>

<div class="hero-subtitle">
Choose her features and create a completely new fictional adult character.
</div>

</div>
""",
    unsafe_allow_html=True,
)


# ============================================================
# PROGRESS
# ============================================================

st.markdown(
    f"""
<div class="progress-box">

<div class="progress-text">
✨ {len(st.session_state.selections)} / {len(FEATURES)} features ready
</div>

</div>
""",
    unsafe_allow_html=True,
)


# ============================================================
# SURPRISE ME
# ============================================================

if st.button(
    "🎲 Surprise Me",
    use_container_width=True,
):

    for category, data in FEATURES.items():

        st.session_state.selections[category] = (
            random.choice(data["options"])
        )

    st.rerun()


# ============================================================
# GET ASSET
# ============================================================

def get_image(category, option):

    image_path = (
        ASSET_DIR
        / category
        / f"{option}.jpg"
    )

    if not image_path.exists():
        return None

    try:
        return Image.open(
            image_path
        ).convert("RGB")

    except Exception:
        return None


# ============================================================
# SHOW CARD
# ============================================================

def show_card(category, option):

    image = get_image(
        category,
        option
    )

    selected = (
        st.session_state.selections[category]
        == option
    )

    name = DISPLAY_NAMES[category][option]


    if image is not None:

        st.image(
            image,
            width="stretch"
        )

    else:

        st.warning(
            f"Missing image: "
            f"{category}/{option}.jpg"
        )


    st.markdown(
        f"""
<div class="card-label">
{"❤️ " if selected else ""}
{name}
</div>
""",
        unsafe_allow_html=True,
    )


    button_text = (
        "❤️ Selected"
        if selected
        else "Select"
    )


    if st.button(
        button_text,
        key=f"choice_{category}_{option}",
        use_container_width=True,
    ):

        st.session_state.selections[category] = option

        st.rerun()


# ============================================================
# FEATURE CARDS
# ============================================================

for category, data in FEATURES.items():

    st.markdown(
        f"""
<div class="category-title">
{data["title"]}
</div>

<div class="category-subtitle">
{data["subtitle"]}
</div>
""",
        unsafe_allow_html=True,
    )


    # Always 2 columns.
    # This keeps the mobile design consistent.

    columns = st.columns(
        2,
        gap="small"
    )


    for index, option in enumerate(
        data["options"]
    ):

        with columns[index % 2]:

            show_card(
                category,
                option
            )


# ============================================================
# SELECTION SUMMARY
# ============================================================

st.markdown("---")

st.markdown(
    """
<div class="category-title">
💗 Your Choices
</div>

<div class="category-subtitle">
Your current selections
</div>
""",
    unsafe_allow_html=True,
)


for category, option in (
    st.session_state.selections.items()
):

    st.markdown(
        f"**{DISPLAY_NAMES[category][option]}** "
        f"— {FEATURES[category]['title']}"
    )


# ============================================================
# CREATE REFERENCE BOARD
# ============================================================

def create_reference_board(
    title,
    items,
):

    width = 448
    height = 448

    board = Image.new(
        "RGB",
        (width, height),
        (245, 245, 248),
    )

    draw = ImageDraw.Draw(board)


    try:

        title_font = ImageFont.truetype(
            "arial.ttf",
            20
        )

        label_font = ImageFont.truetype(
            "arial.ttf",
            13
        )

    except Exception:

        title_font = ImageFont.load_default()
        label_font = ImageFont.load_default()


    # Header

    draw.rectangle(
        (0, 0, width, 50),
        fill=(255, 72, 135),
    )

    draw.text(
        (18, 15),
        title,
        fill="white",
        font=title_font,
    )


    # Grid

    count = len(items)

    if count == 1:

        rows = 1
        cols = 1

    elif count == 2:

        rows = 1
        cols = 2

    else:

        rows = 2
        cols = 2


    cell_width = width // cols

    cell_height = (
        height - 50
    ) // rows


    for index, (
        category,
        option,
    ) in enumerate(items):

        row = index // cols
        col = index % cols


        x1 = col * cell_width
        y1 = (
            50
            + row * cell_height
        )

        x2 = x1 + cell_width
        y2 = y1 + cell_height


        image = get_image(
            category,
            option
        )


        if image is not None:

            image = image.copy()

            image.thumbnail(
                (
                    cell_width - 12,
                    cell_height - 40
                )
            )


            image_x = (
                x1
                + (
                    cell_width
                    - image.width
                ) // 2
            )

            image_y = y1 + 5


            board.paste(
                image,
                (
                    image_x,
                    image_y
                )
            )


        # Border

        draw.rectangle(
            (
                x1 + 3,
                y1 + 3,
                x2 - 3,
                y2 - 3,
            ),
            outline=(210, 210, 215),
            width=2,
        )


        # Label

        label = (
            f"{category.upper()}: "
            f"{DISPLAY_NAMES[category][option]}"
        )


        draw.text(
            (
                x1 + 8,
                y2 - 25,
            ),
            label,
            fill=(30, 30, 35),
            font=label_font,
        )


    return board


# ============================================================
# CREATE FOUR PRIVATE REFERENCE IMAGES
# ============================================================

def create_private_references():

    selections = st.session_state.selections


    reference_1 = create_reference_board(
        "FACE REFERENCE",
        [
            ("face", selections["face"]),
            ("eyes", selections["eyes"]),
            ("nose", selections["nose"]),
            ("lips", selections["lips"]),
        ],
    )


    reference_2 = create_reference_board(
        "HAIR + SKIN",
        [
            ("hair", selections["hair"]),
            ("skin", selections["skin"]),
        ],
    )


    reference_3 = create_reference_board(
        "BODY REFERENCE",
        [
            ("body", selections["body"]),
            ("hands", selections["hands"]),
            ("legs", selections["legs"]),
        ],
    )


    reference_4 = create_reference_board(
        "STYLE REFERENCE",
        [
            ("outfit", selections["outfit"]),
        ],
    )


    return [
        reference_1,
        reference_2,
        reference_3,
        reference_4,
    ]


# ============================================================
# IMAGE → BASE64
# ============================================================

def image_to_base64(image):

    buffer = BytesIO()

    image.save(
        buffer,
        format="JPEG",
        quality=92,
        optimize=True,
    )

    return base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")


# ============================================================
# GENERATION PROMPT
# ============================================================

def build_generation_prompt():

    s = st.session_state.selections


    return f"""
Create ONE completely new fictional adult woman.

She is approximately 25 years old.

The four supplied images are visual reference sheets.

The images are the PRIMARY visual references.

Use the actual appearance shown in the images.
The text below only identifies what each reference represents.

--------------------------------------------------
FACE
--------------------------------------------------

Face shape:
{DISPLAY_NAMES["face"][s["face"]]}

Eyes:
{DISPLAY_NAMES["eyes"][s["eyes"]]}

Nose:
{DISPLAY_NAMES["nose"][s["nose"]]}

Lips:
{DISPLAY_NAMES["lips"][s["lips"]]}

Preserve the selected facial characteristics
shown in the first reference image.

--------------------------------------------------
HAIR + SKIN
--------------------------------------------------

Hair:
{DISPLAY_NAMES["hair"][s["hair"]]}

Skin:
{DISPLAY_NAMES["skin"][s["skin"]]}

The selected skin reference is authoritative.

Preserve the actual visible skin tone.

Do not lighten it.
Do not whiten it.
Do not replace it with a generic skin tone.
Do not substantially alter the visible tone.

The selected hair reference is authoritative.

Preserve the hairstyle, length, texture
and general appearance shown in the reference.

--------------------------------------------------
BODY
--------------------------------------------------

Body:
{DISPLAY_NAMES["body"][s["body"]]}

Hands:
{DISPLAY_NAMES["hands"][s["hands"]]}

Legs:
{DISPLAY_NAMES["legs"][s["legs"]]}

Use these references to create natural adult
human proportions.

Keep the anatomy realistic and coherent.

--------------------------------------------------
STYLE
--------------------------------------------------

Outfit:
{DISPLAY_NAMES["outfit"][s["outfit"]]}

Preserve the general clothing style shown
in the reference.

--------------------------------------------------
FINAL RESULT
--------------------------------------------------

Combine all four reference images into ONE
coherent fictional adult woman.

The final person should look naturally consistent.

Do not create a collage.

Do not show the reference sheets.

Do not create multiple people.

Do not copy a real person.

Create a completely fictional adult character.

Photorealistic photography.

Natural skin texture.

Realistic facial proportions.

Realistic eyes.

Realistic hair.

Realistic hands.

Realistic anatomy.

Natural lighting.

Natural expression.

Full-body portrait.

Face clearly visible.

Body clearly visible.

Tasteful, non-sexual presentation.

No text.

No watermark.

No logo.

No extra fingers.

No extra limbs.

No malformed hands.

No duplicated body parts.

No distorted face.

No cartoon.

No anime.

No plastic-looking skin.
"""


# ============================================================
# GENERATE SECTION
# ============================================================

st.markdown("---")

st.markdown(
    """
<div class="generate-area">

<div class="generate-title">
✨ Ready?
</div>

<div class="generate-subtitle">
Your choices will be combined into one new character.
</div>

</div>
""",
    unsafe_allow_html=True,
)


generate_clicked = st.button(
    "💗 CREATE MY AI GIRLFRIEND",
    type="primary",
    use_container_width=True,
)


# ============================================================
# GENERATION
# ============================================================

if generate_clicked:

    # --------------------------------------------------------
    # Build private references
    # --------------------------------------------------------

    with st.spinner(
        "🧩 Preparing your character..."
    ):

        reference_images = (
            create_private_references()
        )


    # --------------------------------------------------------
    # Encode exactly four references
    # --------------------------------------------------------

    encoded_references = [
        image_to_base64(image)
        for image in reference_images
    ]


    # --------------------------------------------------------
    # Prompt
    # --------------------------------------------------------

    prompt = (
        build_generation_prompt()
    )


    # --------------------------------------------------------
    # Request
    # --------------------------------------------------------

    with st.spinner(
        "💗 AI Creating her..."
    ):

        try:

            response = requests.post(

                AI_API_URL,

                headers={
                    "Authorization":
                        f"Bearer {AI_ACCESS_TOKEN}",

                    "X-Session-ID":
                        st.session_state.session_id,
                },

                json={
                    "prompt": prompt,

                    "images":
                        encoded_references,
                },

                timeout=300,
            )

        except requests.exceptions.Timeout:

            st.error(
                "Generation took too long. Please try again."
            )

            st.stop()

        except requests.exceptions.RequestException:

            st.error(
                "Something went wrong. Please try again."
            )

            st.stop()


    # --------------------------------------------------------
    # Response handling
    # --------------------------------------------------------

    if response.status_code == 401:

        st.error(
            "Something went wrong. Please refresh and try again."
        )

        st.stop()


    if response.status_code == 429:

        st.warning(
            "You're generating too quickly. "
            "Please wait a minute and try again."
        )

        st.stop()


    if response.status_code != 200:

        st.error(
            "Generation failed. Please try again."
        )

        st.stop()


    # --------------------------------------------------------
    # Read image
    # --------------------------------------------------------

    try:

        result = Image.open(
            BytesIO(
                response.content
            )
        ).convert("RGB")

    except Exception:

        st.error(
            "We couldn't create the image this time. "
            "Please try again."
        )

        st.stop()


    # ========================================================
    # RESULT
    # ========================================================

    st.markdown(
        """
<div class="result-title">
💕 Meet Her
</div>

<div class="result-subtitle">
Your fictional AI girlfriend is ready.
</div>
""",
        unsafe_allow_html=True,
    )


    st.image(
        result,
        width="stretch",
    )


    # --------------------------------------------------------
    # Download
    # --------------------------------------------------------

    output = BytesIO()

    result.save(
        output,
        format="JPEG",
        quality=95,
    )


    st.download_button(
        "⬇️ Download Image",
        data=output.getvalue(),
        file_name="my-ai-girlfriend.jpg",
        mime="image/jpeg",
        use_container_width=True,
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
<div style="
    text-align:center;
    color:#aaa;
    font-size:11px;
    padding:35px 0 10px;
">
AI-generated fictional character • For fun & entertainment
</div>
""",
    unsafe_allow_html=True,
)