"""Privacy & FAQ page: what is sent and what is not, how the score is calculated."""
import streamlit as st

from style import NOM_SITE, carte, pied_de_page

st.title("Privacy & FAQ")
st.write(f"{NOM_SITE} is designed to send as little information as possible, "
         "and to make every result traceable.")

st.subheader("Where your data goes")
g, d = st.columns(2)
with g:
    carte("What stays on your computer",
          "Your first and last name, email, phone number, address, links (LinkedIn, GitHub…), "
          "date of birth and age, nationality, gender and family situation. "
          "They are removed from your CV <b>before</b> anything is sent, directly on your machine.")
with d:
    carte("What is sent to Claude (Anthropic)",
          "Your <b>anonymised</b> CV (career, skills, education) and the text of the job offer. "
          "Under Anthropic's terms for its API, this data is not used to train its models.")

st.write("")
st.subheader("Frequently asked questions")

with st.expander("How is the score calculated?"):
    st.markdown("""
The score is **not** a mark given by the AI. It follows a simple, transparent rule:

| | Match | Partial | Missing |
|---|---|---|---|
| **Required** skill (2 points) | 2 | 1 | 0 |
| **Nice-to-have** skill (1 point) | 1 | 0.5 | 0 |

Score = points earned ÷ points possible, out of 100.
Only requirements backed by **verified evidence** count.
""")

with st.expander("What does « AI faithfulness » mean?"):
    st.write("For each requirement, the AI must quote a passage of your CV word for word. "
             "We then check that every quote really exists. A quote that can't be found is rejected, "
             "and a requirement without valid evidence counts as missing. "
             "Faithfulness is the share of accepted quotes: 100% means the AI made nothing up.")

with st.expander("Why are some questions so direct?"):
    st.write("Because recruiters are. « Gap to address » questions target the differences between you "
             "and the job offer; « Prove it » questions ask for concrete facts about your achievements. "
             "Better to think about them now than to discover them in the interview.")

with st.expander("Are my files kept?"):
    st.write("Uploaded files are read and deleted straight away. To avoid paying twice for the same analysis, "
             "Claude's answers are kept in the app's « cache » folder: they contain the anonymised CV, "
             "never your contact details. Deleting that folder erases everything.")

with st.expander("Which formats are accepted?"):
    st.write("PDF files (with real text, not a scanned photo) and text files (.txt). "
             "Word files will be supported later.")

with st.expander("Does a good score guarantee an interview?"):
    st.write("No. The score measures how well what is written in your CV matches what the job offer asks for. "
             "It doesn't account for your motivation, your network or how you present yourself. "
             "It's a tool to practise, not a verdict.")

with st.expander("What are the known limits?"):
    st.write("Anonymisation is automatic: an unusually written personal detail may slip through. "
             "The AI may also misread a vague job offer. If in doubt, check the quotes.")

pied_de_page()
