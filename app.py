import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import date, datetime
from io import BytesIO
from db_store import initialize_session, save_record

st.set_page_config(page_title="ProChitex Lab", page_icon="🧪", layout="wide")
st.markdown("""
<style>
.stApp {background: linear-gradient(120deg,#f5faf7 0%,#f4f7fb 100%);}
[data-testid="stSidebar"] {background:#eaf4ee;}
h1,h2,h3 {color:#174d3a;}
div[data-testid="stMetric"] {background:white;padding:14px;border-radius:12px;border:1px solid #dce9e0;}
</style>
""", unsafe_allow_html=True)

initialize_session(st)

st.title("🧪 ProChitex Lab")
st.caption("Chitosan + Egyptian Propolis | Film-Forming Spray Research & Development Workspace")
st.info("Research organizer and calculation aid—not a validated formulation, medical product, or substitute for supervisor-led lab testing.")

pages = ["Dashboard","Formulation Designer","Ingredient Library","Prototype Tracker","Stability Lab","Efficacy Testing","Safety & Risk Log","Data Analyzer","Research Assistant","Reports & Export"]
page = st.sidebar.radio("Navigate", pages)
st.sidebar.markdown("---")
st.sidebar.caption("Project: Preventive film-forming spray for the interdigital skin area. All formulation and test decisions require qualified scientific review.")

def dataframe_or_empty(items, cols=None):
    return pd.DataFrame(items) if items else pd.DataFrame(columns=cols or [])

if page == "Dashboard":
    f, e, s, a = st.session_state.formulations, st.session_state.experiments, st.session_state.stability, st.session_state.efficacy
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Formulations",len(f)); c2.metric("Prototype logs",len(e)); c3.metric("Stability entries",len(s)); c4.metric("Efficacy entries",len(a))
    st.subheader("Project overview")
    st.write("**Goal:** Develop and scientifically evaluate a chitosan–Egyptian propolis film-forming spray as a potential preventive skin barrier product.")
    st.write("**Current open decisions:** chitosan grade/specification, propolis extract characterization, solvent/vehicle choice, target properties, packaging/spray compatibility, and test protocols.")
    st.subheader("R&D workflow")
    st.markdown("1. Define product requirements and literature evidence\n2. Characterize ingredients and compatibility\n3. Design and document candidate formulations under supervisor review\n4. Evaluate physical properties and spray/film performance\n5. Run stability, efficacy and safety studies using approved protocols\n6. Analyze results, document limitations, and prepare reports")
    st.subheader("Latest records")
    st.dataframe(dataframe_or_empty(e[-5:]), use_container_width=True)

elif page == "Formulation Designer":
    st.subheader("Formulation Designer")
    st.warning("Calculator supports mass-balance and concentration bookkeeping only. It does not recommend medically safe ingredient levels or create a validated recipe.")
    with st.form("formulation"):
        name=st.text_input("Formulation / batch ID",f"F-{len(st.session_state.formulations)+1:03d}")
        batch_g=st.number_input("Target batch mass (g)",min_value=0.1,value=100.0,step=10.0)
        chitosan=st.number_input("Chitosan target (% w/w; supervisor-defined)",min_value=0.0,max_value=100.0,value=0.0,step=0.1)
        propolis=st.number_input("Propolis extract target (% w/w; supervisor-defined)",min_value=0.0,max_value=100.0,value=0.0,step=0.1)
        other=st.number_input("Other components total (% w/w)",min_value=0.0,max_value=100.0,value=0.0,step=0.1)
        notes=st.text_area("Rationale, source, constraints and notes")
        submit=st.form_submit_button("Calculate & save formulation")
    total=chitosan+propolis+other
    st.metric("Mass balance",f"{total:.2f}%")
    if total <= 100:
        st.write(f"Chitosan mass: **{batch_g*chitosan/100:.3f} g**")
        st.write(f"Propolis extract mass: **{batch_g*propolis/100:.3f} g**")
        st.write(f"Other components: **{batch_g*other/100:.3f} g**")
        st.write(f"Remaining mass to 100%: **{batch_g*(100-total)/100:.3f} g** (not automatically assigned; define vehicle/components in approved protocol)")
    else: st.error("Percent total exceeds 100%. Check entries.")
    if submit:
        if total <= 100:
            record={"ID":name,"Date":str(date.today()),"Batch_g":batch_g,"Chitosan_%":chitosan,"Propolis_%":propolis,"Other_%":other,"Total_%":total,"Notes":notes}
            save_record("formulations", record)
            st.session_state.formulations.append(record)
            st.success("Saved to this session.")
        else: st.error("Cannot save: total exceeds 100%.")
    st.dataframe(dataframe_or_empty(st.session_state.formulations),use_container_width=True)

elif page == "Ingredient Library":
    st.subheader("Ingredient Library")
    st.caption("Record supplier documents, specifications, certificates and literature; do not treat placeholder notes as confirmed specifications.")
    with st.form("ingredient"):
        ing=st.text_input("Ingredient / material")
        role=st.text_input("Role")
        grade=st.text_input("Grade, supplier, batch or specification")
        source=st.text_input("Reference / document")
        notes=st.text_area("Notes, known risks, compatibility questions")
        add=st.form_submit_button("Add ingredient")
    if add and ing:
        record={"Ingredient":ing,"Role":role,"Notes":f"{grade} | {source} | {notes}"}
        save_record("ingredients", record)
        st.session_state.ingredients.append(record)
        st.success("Ingredient record added.")
    st.dataframe(dataframe_or_empty(st.session_state.ingredients),use_container_width=True)

elif page == "Prototype Tracker":
    st.subheader("Prototype Tracker / Lab Notebook")
    with st.form("prototype"):
        pid=st.text_input("Prototype ID")
        f_id=st.selectbox("Linked formulation",["Unlinked"]+[x["ID"] for x in st.session_state.formulations])
        dt=st.date_input("Date",value=date.today())
        appearance=st.text_input("Appearance / color")
        odor=st.text_input("Odor (descriptive observation)")
        viscosity=st.text_input("Viscosity / flow observation (method if measured)")
        spray=st.selectbox("Spray performance observation",["Not assessed","Poor","Acceptable","Good","Instrumentally measured"])
        film=st.selectbox("Film formation observation",["Not assessed","Incomplete","Uneven","Continuous","Instrumentally measured"])
        dry=st.text_input("Drying time / method (if measured)")
        package=st.text_input("Container / nozzle")
        deviations=st.text_area("Deviations, raw observations, next steps")
        save=st.form_submit_button("Save prototype log")
    if save:
        record={"ID":pid,"Formulation":f_id,"Date":str(dt),"Appearance":appearance,"Odor":odor,"Viscosity":viscosity,"Spray":spray,"Film":film,"Drying":dry,"Package":package,"Notes":deviations}
        save_record("experiments", record)
        st.session_state.experiments.append(record)
        st.success("Prototype record saved.")
    st.dataframe(dataframe_or_empty(st.session_state.experiments),use_container_width=True)

elif page == "Stability Lab":
    st.subheader("Stability Lab")
    st.warning("Use a stability protocol designed and approved by your supervisor. This page records observations; it does not set storage conditions or establish shelf life.")
    with st.form("stability"):
        sample=st.text_input("Sample / formulation ID")
        timepoint=st.text_input("Timepoint (e.g. day/week label)")
        condition=st.text_input("Protocol condition label (as approved)")
        ph=st.number_input("pH (optional measured value)",min_value=0.0,max_value=14.0,value=7.0,step=0.1)
        color=st.text_input("Color / appearance")
        odor=st.text_input("Odor")
        separation=st.selectbox("Separation / precipitation",["Not assessed","None observed","Observed","Measurement needed"])
        viscosity=st.text_input("Viscosity / flow result and method")
        spray=st.text_input("Spray/nozzle function")
        result=st.text_area("Raw data, instrument, deviations and notes")
        save=st.form_submit_button("Save stability entry")
    if save:
        record={"Sample":sample,"Timepoint":timepoint,"Condition":condition,"pH":ph,"Color":color,"Odor":odor,"Separation":separation,"Viscosity":viscosity,"Spray":spray,"Notes":result}
        save_record("stability", record)
        st.session_state.stability.append(record)
        st.success("Stability record saved.")
    st.dataframe(dataframe_or_empty(st.session_state.stability),use_container_width=True)

elif page == "Efficacy Testing":
    st.subheader("Efficacy Testing Data")
    st.warning("Only enter data from approved, supervisor-led microbiology protocols in an appropriately equipped lab. This app does not provide organism handling, culture, incubation, or antimicrobial test instructions.")
    with st.form("efficacy"):
        study=st.text_input("Study / protocol ID")
        sample=st.text_input("Sample / formulation ID")
        organism=st.text_input("Organism / test panel (as approved)")
        method=st.text_input("Validated method / reference")
        control=st.text_input("Control(s) and rationale")
        endpoint=st.text_input("Endpoint and unit (e.g. inhibition metric)")
        result=st.text_input("Result (numeric or qualitative)")
        replicate=st.text_input("Replicate / sample number")
        notes=st.text_area("Raw data location, limitations and interpretation notes")
        save=st.form_submit_button("Save efficacy record")
    if save:
        record={"Study":study,"Sample":sample,"Organism":organism,"Method":method,"Controls":control,"Endpoint":endpoint,"Result":result,"Replicate":replicate,"Notes":notes}
        save_record("efficacy", record)
        st.session_state.efficacy.append(record)
        st.success("Efficacy record saved.")
    st.dataframe(dataframe_or_empty(st.session_state.efficacy),use_container_width=True)

elif page == "Safety & Risk Log":
    st.subheader("Safety, Risk & Regulatory Log")
    st.warning("A log is not a safety approval. Skin compatibility, irritation/sensitization, microbiological quality, intended-use claims and regulatory status need qualified review and suitable testing.")
    with st.form("safety"):
        hazard=st.text_input("Potential hazard / concern")
        source=st.text_input("Source / ingredient / process")
        exposure=st.text_input("Possible exposure / use scenario")
        mitigation=st.text_area("Risk reduction / control proposed (review required)")
        status=st.selectbox("Review status",["Open","Needs supervisor review","Evidence collected","Closed by qualified reviewer"])
        reference=st.text_input("Evidence / reference / reviewer")
        save=st.form_submit_button("Add risk record")
    if save:
        record={"Hazard":hazard,"Source":source,"Exposure":exposure,"Mitigation":mitigation,"Status":status,"Evidence/Reviewer":reference}
        save_record("safety", record)
        st.session_state.safety.append(record)
        st.success("Risk record saved.")
    st.dataframe(dataframe_or_empty(st.session_state.safety),use_container_width=True)

elif page == "Data Analyzer":
    st.subheader("Data Analyzer")
    st.write("Upload CSV/XLSX data to inspect, summarize and plot numeric results. Remove confidential or identifying information first.")
    file=st.file_uploader("Upload data",type=["csv","xlsx"])
    if file:
        try:
            df=pd.read_csv(file) if file.name.endswith(".csv") else pd.read_excel(file)
            st.dataframe(df,use_container_width=True)
            numeric=df.select_dtypes(include=np.number)
            if not numeric.empty:
                st.subheader("Descriptive statistics")
                st.dataframe(numeric.describe().T,use_container_width=True)
                col=st.selectbox("Numeric variable to plot",numeric.columns)
                st.line_chart(numeric[col])
            else: st.info("No numeric columns detected.")
        except Exception as ex: st.error(f"Could not read file: {ex}")
    all_data=st.selectbox("Analyze saved data",["None","Formulations","Prototype Tracker","Stability","Efficacy"])
    mapping={"Formulations":st.session_state.formulations,"Prototype Tracker":st.session_state.experiments,"Stability":st.session_state.stability,"Efficacy":st.session_state.efficacy}
    if all_data!="None":
        df=dataframe_or_empty(mapping[all_data]); st.dataframe(df,use_container_width=True)
        if not df.empty: st.download_button("Download selected data CSV",df.to_csv(index=False).encode("utf-8"),f"{all_data.lower().replace(' ','_')}.csv","text/csv")

elif page == "Research Assistant":
    st.subheader("Research Assistant")
    st.write("Use this space to frame literature questions and record evidence. The app is not connected to a live AI or literature database in this starter version.")
    questions=["What properties of chitosan affect film formation and sprayability?","How does propolis extract composition vary with source and extraction method?","What compatibility, characterization and quality-control data are missing?","Which validated methods are appropriate for the intended efficacy claims?","What evidence is required for skin safety and intended use?"]
    st.markdown("**Suggested research questions**")
    for q in questions: st.markdown(f"- {q}")
    with st.form("research"):
        title=st.text_input("Paper / source title")
        doi=st.text_input("DOI / URL / citation")
        question=st.text_area("Research question")
        finding=st.text_area("Your summary of findings")
        evidence=st.selectbox("Evidence status",["Peer-reviewed source","Guideline / standard","Preprint","Supplier document","Unverified / needs checking"])
        limitations=st.text_area("Limitations, applicability and follow-up")
        save=st.form_submit_button("Save research note")
    if save:
        record={"Title":title,"Reference":doi,"Question":question,"Finding":finding,"Evidence":evidence,"Limitations":limitations}
        save_record("research", record)
        st.session_state.research.append(record)
        st.success("Research note saved.")
    st.dataframe(dataframe_or_empty(st.session_state.research),use_container_width=True)

elif page == "Reports & Export":
    st.subheader("Reports & Export")
    st.write("Export your session records for supervisor review. Records are stored in SQLite locally, or in Supabase when cloud credentials are configured.")
    tables={"Formulations":st.session_state.formulations,"Ingredients":st.session_state.ingredients,"Prototype Tracker":st.session_state.experiments,"Stability":st.session_state.stability,"Efficacy":st.session_state.efficacy,"Safety":st.session_state.safety}
    if "research" in st.session_state: tables["Research Notes"]=st.session_state.research
    for label,items in tables.items():
        df=dataframe_or_empty(items)
        st.write(f"**{label}** — {len(df)} records")
        st.download_button(f"Download {label} CSV",df.to_csv(index=False).encode("utf-8"),f"prochitex_{label.lower().replace(' ','_')}.csv","text/csv",key=f"dl_{label}")
    summary=f"""# ProChitex Lab — Project Summary
Date: {date.today()}
Project: Chitosan + Egyptian Propolis Film-Forming Spray
Intended concept: Potential preventive film/barrier product for interdigital skin area
Formulations logged: {len(st.session_state.formulations)}
Prototype records: {len(st.session_state.experiments)}
Stability records: {len(st.session_state.stability)}
Efficacy records: {len(st.session_state.efficacy)}
Safety risk records: {len(st.session_state.safety)}

Important: This is an R&D concept and data organizer. It does not establish formulation validity, efficacy, safety, shelf life, or regulatory approval.
"""
    st.download_button("Download project summary TXT",summary.encode("utf-8"),"ProChitex_Project_Summary.txt","text/plain")
