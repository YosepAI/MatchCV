"""Privacy & FAQ content (shown in Settings)."""
import streamlit as st

from style import NOM_SITE, carte


def afficher_faq() -> None:
    st.write(f"{NOM_SITE} is designed to send as little information as possible, "
             "and to make every result traceable.")
    g, d = st.columns(2)
    with g:
        carte("What stays on your computer",
              "Your first and last name, email, phone number, address, links (LinkedIn, GitHub…), "
              "date of birth and age, nationality, gender and family situation. "
              "They are removed from your CV <b>before</b> the analysis, directly on your machine.")
    with d:
        carte("What is sent for analysis",
              "Only your <b>anonymised</b> CV (career, skills, education) and the text of the job offer, "
              "to our secure analysis service. This data is not used to train any model.")
    st.write("")
    with st.expander("How is the score calculated?"):
        st.markdown("""
The score follows a simple, transparent rule:

| | Match found | Partial match | Not shown |
|---|---|---|---|
| **Required** (2 points) | 2 | 1 | 0 |
| **Nice to have** (1 point) | 1 | 0.5 | 0 |

Score = points earned ÷ points possible, out of 100.
Only requirements backed by **a quote checked in your CV** count.
""")
    with st.expander("How is the evidence checked?"):
        st.write("Each strength must be backed by a passage of your CV, quoted word for word. "
                 "Every quote is then checked against your CV. A quote that can't be found is rejected, "
                 "and a requirement without a valid quote counts as « not shown ».")
    with st.expander("Why are some questions so direct?"):
        st.write("Because recruiters are. « Gap to address » questions target the differences between your CV "
                 "and the job offer; « Prove it » questions ask for concrete facts about your achievements.")
    with st.expander("What is stored, and how do I delete it?"):
        st.write("Uploaded files are read, then deleted straight away. Your account and your analyses are saved "
                 "so you can find them again. You can delete your analyses in Settings, "
                 "and your whole account in My profile.")
    with st.expander("Which formats are accepted?"):
        st.write("PDF files (with real text, not a scanned photo) and text files (.txt). "
                 "You can also paste the job offer as text.")
    with st.expander("Does a good score guarantee an interview?"):
        st.write("No. The score measures how well what is written in your CV matches the job offer. "
                 "It doesn't account for your motivation, your network or how you present yourself.")
