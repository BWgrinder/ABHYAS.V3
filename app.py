import streamlit as st
from engine.document_reader import read_upload
from engine.topic_engine import analyse_material
from reports.pdf_report import make_pdf

st.set_page_config(page_title='ABHYAS | Your Exams. Decoded.', page_icon='A', layout='wide')
st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sora:wght@400;500;600;700&display=swap');
html,body,[class*="css"]{font-family:Inter,sans-serif}.stApp{background:#0A1222;color:#fff}
h1,h2,h3{font-family:Sora,sans-serif!important;color:#fff}
[data-testid="stSidebar"]{background:#101D32}
[data-testid="stMetric"]{background:#13233B;padding:14px;border:1px solid #263D5D;border-radius:14px}
.ab-muted{color:#A9C7FF}div.stButton>button{background:#4F8CFF;color:white;border:0;border-radius:10px;font-weight:600}
</style>''', unsafe_allow_html=True)

if 'analysis' not in st.session_state: st.session_state.analysis=None
with st.sidebar:
    st.markdown('## ABHYAS')
    st.caption('Your Exams. Decoded.')
    page=st.radio('Workspace',['Analyse syllabus','How scoring works'])
    st.divider(); st.caption('V3 · Evidence-led revision')

if page=='How scoring works':
    st.title('How ABHYAS prioritises topics')
    st.write('Priority is a revision-planning indicator, not a prediction that a topic will appear in your exam.')
    st.markdown('- Topics are taken from the syllabus you provide.\n- Uploaded papers and worksheets provide supporting evidence.\n- Exam weightage is separate and is not invented when no verified blueprint or adequate paper set is available.\n- Keyword matching is an early baseline; it can miss synonyms and requires review.')
else:
    st.title('Your exams. decoded.')
    st.markdown('<p class="ab-muted">Turn your syllabus and study material into a focused revision plan.</p>',unsafe_allow_html=True)
    a,b,c=st.columns(3)
    with a: board=st.selectbox('Board',['ICSE / CISCE','CBSE','State Board','Other'])
    with b: grade=st.selectbox('Class / Grade',[f'Class {i}' for i in range(8,13)])
    with c: subject=st.text_input('Subject',placeholder='e.g. Chemistry')
    d,e=st.columns(2)
    with d: exam_type=st.selectbox('Exam type',['Unit test','Mid-term','Final examination','Pre-board','Other'])
    with e: exam_date=st.date_input('Exam date',value=None)
    syllabus=st.text_area('Syllabus portion',height=140,placeholder='Paste the topics included in your exam. One topic per line works best.')
    st.subheader('Add study material')
    st.caption('Optional: school papers, worksheets, question banks, revision sheets or previous papers.')
    uploads=st.file_uploader('Upload PDF, DOCX or TXT files',type=['pdf','docx','txt'],accept_multiple_files=True)
    st.caption('Scanned PDFs may need OCR; OCR is not included in this first build.')
    if st.button('Analyse my revision priorities',type='primary',use_container_width=True):
        if not subject.strip(): st.error('Enter a subject to continue.')
        elif not syllabus.strip() and not uploads: st.error('Add a syllabus portion or at least one study document.')
        else:
            docs=[]
            with st.spinner('Reading material and identifying topic evidence...'):
                for up in uploads or []:
                    try: docs.append({'name':up.name,'text':read_upload(up)})
                    except Exception as ex: st.warning(f'Could not read {up.name}: {ex}')
                result=analyse_material(syllabus,docs)
                result['meta']={'board':board,'grade':grade,'subject':subject,'exam_type':exam_type,'exam_date':str(exam_date) if exam_date else 'Not specified'}
                st.session_state.analysis=result
    result=st.session_state.analysis
    if result:
        st.divider(); st.subheader('Your Top 10 revision topics')
        m=result['meta']; st.caption(f"{m['board']} · {m['grade']} · {m['subject']} · {m['exam_type']}")
        st.info(result['limitations'])
        if not result['topics']: st.warning('No usable topics found. Add a clearer, topic-wise syllabus.')
        else:
            for item in result['topics'][:10]:
                with st.container(border=True):
                    x,y,z=st.columns([.65,4,1])
                    x.markdown(f"### #{item['rank']}")
                    y.markdown(f"**{item['topic']}**")
                    y.caption(item['reason'])
                    if item['evidence']: y.caption('Evidence: '+' · '.join(item['evidence'][:3]))
                    z.metric('Priority',f"{item['priority']}%")
                    st.caption('Relative revision priority — not exam probability or verified exam weightage.')
            st.download_button('Download Top 10 as PDF',make_pdf(result),'ABHYAS_Top_10_Revision_Topics.pdf','application/pdf',use_container_width=True)
        st.subheader('Current build limitations')
        st.write('This foundation uses text extraction and transparent topic matching. AI semantic matching, official curriculum research, OCR, competency-based practice generation and sourced similar-question matching are not implemented yet.')
