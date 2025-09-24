import streamlit as st
from together import Together
import re
import ast
import pycountry

# Initialize Together client
client = Together(api_key="b1cf20f41d8148dfcc109fde6e866bc15fd63a9a8353e1095dffc164f283eb4c")

st.set_page_config(page_title="💰 Advisor-X", layout="centered")

# --- CSS Styling ---
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&display=swap');
        html, body, [class*="css"] {
            font-family: 'Roboto', sans-serif;
            background-color: #ffffff;
            color: #D35400;
        }
        h1, h2 { color: #D35400; }
        h3 { color: #FF0000 !important; }
        .stButton>button {
            background-color: #F39C12;
            color: white;
            padding: 0.6em 1.2em;
            border: none;
            border-radius: 12px;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        .stButton>button:hover {
            background-color: #FBE7A1;
            transform: scale(1.05);
        }
        .section-card {
            background-color: #FFE5B4;
            padding: 1.5em;
            margin-top: 1.5em;
            border-radius: 15px;
            box-shadow: 0 4px 16px rgba(243, 156, 18, 0.3);
        }
            .stSidebar .stButton button {
        background-color: #F39C12;
        border-radius: 10px;
        margin-bottom: 15px;
        font-weight: bold;
        color: white;
    }
        .center-text { text-align: center; }
    </style>
""", unsafe_allow_html=True)

# --- Helper Functions ---
def send_prompt(prompt: str, placeholder=None) -> str:
    if placeholder:
        placeholder.markdown("Thinking...")
    response = client.chat.completions.create(
        model="deepseek-ai/DeepSeek-V3",
        messages=[
            {"role": "system", "content": "You are a helpful financial assistant."},
            {"role": "user", "content": prompt}
        ]
    )
    output = response.choices[0].message.content.strip()
    if placeholder:
        placeholder.markdown(output)
    return output

def extract_dict(response: str) -> dict:
    match = re.search(r"\{[\s\S]*?\}", response)
    if match:
        try:
            return ast.literal_eval(match.group(0))
        except Exception as e:
            st.error(f"Error parsing dictionary: {e}")
    return {}

# --- UI Setup ---
st.markdown("<h1 class='center-text'>💰 Advisor-X</h1>", unsafe_allow_html=True)
st.markdown("<p class='center-text' style='font-size: 18px;'>Empowering your financial future with AI guidance</p>", unsafe_allow_html=True)

country_list = sorted([country.name for country in pycountry.countries])


with st.sidebar:
        st.markdown("")
        st.header("👤 User Profile")
        age = st.number_input("Age", min_value=18, max_value=100)
        country = st.selectbox("Country", options=country_list)
        job = st.text_input("Job Title")
        income = st.number_input("Monthly Income (in local currency)", min_value=0)
        debt = st.number_input("Existing Debts (in local currency)", min_value=0)
        loan_purpose = st.text_input("Loan Purpose (Optional)")


option = st.radio("🤖 Choose Assistant Type", ["Loan Recommendation", "Financial Advisory", "Tax Recommendation"])

user_prompt = (
    f"I'm {age} years old, working as a {job} in {country}. "
    f"My monthly income is {income} and my existing debts are {debt}. "
    f"All amounts are in the local currency of {country}."
)
if loan_purpose.strip():
    user_prompt += f" Loan purpose: {loan_purpose}."

if st.button("🚀 Get AI Recommendation"):
    with st.spinner("🧠 Thinking..."):
        profile_response = send_prompt(f"""
Extract this user information as a Python dictionary:
- Age
- Employment status
- Monthly income
- Country
- Existing debts
- Loan purpose (if any)

User prompt: "{user_prompt}"
""")
        profile = extract_dict(profile_response)

        if not profile:
            st.error("❌ Could not extract profile. Try again.")
        else:
            st.markdown("<div class='section-card'><h3>📊 Extracted Profile</h3></div>", unsafe_allow_html=True)
            st.json(profile)

            if option == "Loan Recommendation":
                combined_prompt = f"""
Given the profile: {profile}, do the following:
1. List 5 eligible loan types and explain.
2. Match top 3 loan types from a fixed list (Personal, Home, Car, Education, Business) with justification.
3. Assess loan repayment risk (Low/Medium/High) and explain.
4. Give a final loan recommendation.
5. Estimate monthly EMI for each recommended loan over 5 years. Choose loan amounts suitable for the profile.
Use EMI formula: E = P * r * (1 + r)^n / ((1 + r)^n - 1), with P=loan amount, r=monthly rate, n=60.
Return response in structured format:
---
Eligibility:
...

Top Matches:
...

Risk:
...

Final Recommendation:
...

EMI Calculation:
...
"""
                section = st.empty()
                response = send_prompt(combined_prompt, section)

            elif option == "Financial Advisory":
                combined_prompt = f"""
Based on profile {profile}:
1. Suggest a monthly budget plan.
2. Recommend 3 suitable investment options.
3. Map long-term goals and how to achieve them.
4. Suggest budget optimizations.
Format clearly with headings.
"""
                section = st.empty()
                response = send_prompt(combined_prompt, section)

            elif option == "Tax Recommendation":
                combined_prompt = f"""
Given: Age={age}, Income={income}, Country={country}, Debts={debt}.
1. List relevant tax rules.
2. Suggest tax-saving strategies.
3. Explain how each strategy works.
Format clearly with headings.
"""
                section = st.empty()
                response = send_prompt(combined_prompt, section)

            #st.markdown("<div class='section-card'><h3>🔹 AI Response</h3></div>", unsafe_allow_html=True)
            #st.markdown(f"<pre>{response}</pre>", unsafe_allow_html=True)
