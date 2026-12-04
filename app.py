import json, tempfile
from pathlib import Path
import streamlit as st
from config import DATABASE_PATH
from core.engine import ReliefEngine
from storage.database import Database
from core.trace_manager import format_trace

st.set_page_config(page_title="FloodRelief AI",page_icon="🌊",layout="wide")
st.markdown("""<style>
.main{background:#f4f7fb}.block-container{padding-top:1.5rem}
.hero{padding:1.2rem 1.5rem;border-radius:14px;background:linear-gradient(110deg,#102a43,#176b87);color:white}
.metric{background:white;padding:1rem;border-radius:12px;border:1px solid #e5edf3}
</style>""",unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🌊 FloodRelief AI</h1><p>Smart disaster relief planning · Evidence-led operational dashboard</p></div>',unsafe_allow_html=True)
db=Database(DATABASE_PATH); state=db.load_state()
last_run=state.get("last_run",{})
if last_run.get("mode")=="offline_rules":
    st.info(
        f"Offline rules processed {last_run.get('new_messages',0)} message(s), "
        f"extracted {last_run.get('facts_extracted',0)} fact(s), and found "
        f"{last_run.get('conflicts_detected',0)} conflict(s). "
        "Zero external model calls is expected in offline mode."
    )
with st.sidebar:
    st.subheader("Message intake")
    uploaded=st.file_uploader("Upload TXT message file",type=["txt"])
    typed=st.text_area("Or paste a new message",height=160,placeholder="Paste an incoming operational message…")
    if st.button("Process messages",type="primary",use_container_width=True):
        if uploaded:
            content=uploaded.getvalue()
        elif typed.strip(): content=typed.encode("utf-8")
        else: st.warning("Upload a TXT file or paste a message."); st.stop()
        if len(content)>2_000_000: st.error("File exceeds 2 MB limit."); st.stop()
        with tempfile.NamedTemporaryFile(suffix=".txt",delete=False) as f:
            f.write(content); temp=f.name
        try:
            ReliefEngine(DATABASE_PATH).process_file(temp); st.success("Messages processed."); st.rerun()
        except Exception as e: st.error(f"Processing failed: {e}")
        finally: Path(temp).unlink(missing_ok=True)
    if st.button("Refresh dashboard"): st.rerun()

plan=state.get("plan",{}); validation=state.get("validation",[])
facts=state.get("facts",[])
families=plan.get("shelter",{}).get("total_families")
camps=plan.get("shelter",{}).get("camps",[])
people=None
cols=st.columns(4)
metrics=[("Messages",len(state.get("messages",[]))),("Displaced families",families if families is not None else "Unknown"),("Camps",len(camps)),("Validation", "FAIL" if any(v["result"]=="FAIL" for v in validation) else "Review" if validation else "Not run")]
for col,(label,value) in zip(cols,metrics):
    with col: st.markdown(f'<div class="metric"><small>{label}</small><h2>{value}</h2></div>',unsafe_allow_html=True)
st.write("")
tabs=st.tabs(["Shelter","Food","Transport","Medical","Budget","Volunteer shifts","Messages","Conflicts & validation","Model trace","Exports"])
areas=["shelter","food","transport","medical","budget","shifts"]
for tab,area in zip(tabs[:6],areas):
    with tab:
        st.subheader(area.title()+" plan")
        data=plan.get(area,{})
        if data: st.json(data)
        else: st.info("No plan data yet. Submit messages to begin.")
with tabs[6]:
    st.subheader("Incoming messages")
    for m in state.get("messages",[]):
        with st.expander(f"{m.get('sender') or 'Unknown sender'} · {m.get('date') or 'Undated'}"):
            st.code(m.get("original_text",""))
with tabs[7]:
    st.subheader("Conflicts")
    if state.get("conflicts"): st.json(state["conflicts"])
    else: st.success("No detected fact conflicts.")
    st.subheader("Validation")
    if validation: st.dataframe(validation,use_container_width=True)
    else: st.info("Validation will appear when enough supported data is available.")
with tabs[8]:
    st.subheader("Actual model-call trace")
    if state.get("traces"):
        for i,t in enumerate(reversed(state["traces"]),1):
            with st.expander(f"Run {len(state['traces'])-i+1} · {t['totals']['calls']} calls"):
                st.json(t["totals"])
                if t["totals"]["calls"]==0:
                    st.caption("Offline rules ran without contacting an AI provider. Review extracted evidence in the area tabs.")
                st.code(t["text"])
    else: st.info("No model calls recorded. Offline mode does not fabricate trace entries.")
with tabs[9]:
    st.subheader("Export")
    st.download_button("Download operational plan (JSON)",json.dumps(state,ensure_ascii=False,indent=2,default=str),file_name="floodrelief_state.json",mime="application/json")
    try:
        import tempfile
        from core.pdf_export import export_pdf
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            pdf_path=tmp.name
        export_pdf(state,pdf_path)
        st.download_button("Download operational report (PDF)",Path(pdf_path).read_bytes(),file_name="floodrelief_report.pdf",mime="application/pdf")
        Path(pdf_path).unlink(missing_ok=True)
    except Exception as exc:
        st.warning(f"PDF export unavailable: {exc}")
    if state.get("traces"):
        st.download_button("Download complete model trace (TXT)","\\n".join(t["text"] for t in state["traces"]),file_name="model_trace.txt",mime="text/plain")
    st.caption("PDF export is not included in this baseline build; use JSON exports for auditability.")
